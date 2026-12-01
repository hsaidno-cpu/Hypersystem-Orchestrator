#!/usr/bin/env python3
"""Minimal read-only GitHub REST client used by HSAR evidence collectors."""
from __future__ import annotations

import io
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from typing import Any

API_BASE = "https://api.github.com"
API_VERSION = "2022-11-28"


class GitHubAPIError(RuntimeError):
    def __init__(self, status: int, message: str):
        super().__init__(f"GitHub API request failed ({status}): {message}")
        self.status = status


class GitHubAPI:
    """Read-only API client. It never performs repository writes or git execution."""

    def __init__(self, token: str | None = None, timeout: int = 45):
        self.token = token or os.environ.get("HSAR_SOURCE_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN")
        self.timeout = timeout

    def _request(self, path_or_url: str, accept: str = "application/vnd.github+json") -> bytes:
        url = path_or_url if path_or_url.startswith("https://") else API_BASE + path_or_url
        if not url.startswith(API_BASE + "/") and not url.startswith("https://"):
            raise ValueError("unsupported GitHub API URL")
        headers = {
            "Accept": accept,
            "X-GitHub-Api-Version": API_VERSION,
            "User-Agent": "HSAR-SOM-Evidence-Collector/1.0"
        }
        if self.token and url.startswith(API_BASE + "/"):
            headers["Authorization"] = f"Bearer {self.token}"
        request = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            # Never include response bodies or request headers: they may contain sensitive data.
            raise GitHubAPIError(exc.code, exc.reason or "remote request rejected") from exc
        except urllib.error.URLError as exc:
            raise GitHubAPIError(0, getattr(exc, "reason", "network error")) from exc

    def get_json(self, path: str) -> dict[str, Any]:
        raw = self._request(path)
        try:
            value = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise GitHubAPIError(502, "GitHub returned invalid JSON") from exc
        if not isinstance(value, dict):
            raise GitHubAPIError(502, "GitHub returned a non-object JSON response")
        return value

    def get_bytes(self, path: str) -> bytes:
        return self._request(path, accept="application/vnd.github+json")

    def get_contents_file(self, repository: str, path: str, ref: str) -> tuple[bytes, str]:
        encoded = urllib.parse.quote(path, safe="/")
        query = urllib.parse.urlencode({"ref": ref})
        value = self.get_json(f"/repos/{repository}/contents/{encoded}?{query}")
        if value.get("type") != "file" or value.get("encoding") != "base64":
            raise GitHubAPIError(422, f"source path is not a base64 file: {path}")
        import base64
        try:
            raw = base64.b64decode(value["content"], validate=False)
        except (KeyError, ValueError) as exc:
            raise GitHubAPIError(502, f"invalid file payload for {path}") from exc
        return raw, str(value.get("sha", ""))

    def get_blob(self, repository: str, blob_sha: str) -> bytes:
        value = self.get_json(f"/repos/{repository}/git/blobs/{blob_sha}")
        if value.get("encoding") != "base64":
            raise GitHubAPIError(502, "blob was not returned as base64")
        import base64
        try:
            return base64.b64decode(value["content"], validate=False)
        except (KeyError, ValueError) as exc:
            raise GitHubAPIError(502, "invalid blob payload") from exc

    def get_job_logs(self, repository: str, job_id: int) -> str:
        raw = self.get_bytes(f"/repos/{repository}/actions/jobs/{job_id}/logs")
        if raw[:2] == b"PK":
            chunks = []
            try:
                with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                    for name in sorted(archive.namelist()):
                        if name.lower().endswith(".txt"):
                            chunks.append(archive.read(name).decode("utf-8", errors="replace"))
            except (zipfile.BadZipFile, OSError) as exc:
                raise GitHubAPIError(502, "workflow log archive is invalid") from exc
            return "\n".join(chunks)
        return raw.decode("utf-8", errors="replace")
