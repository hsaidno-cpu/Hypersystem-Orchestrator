"""Create and validate a controlled OpenQodex #645 staged-review fixture."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess  # nosec B404 - fixed git argv only; no shell is used
import sys
from pathlib import Path
from typing import Any

CHANGED_FILE_COUNT = 144
SPOOL_RECORD_COUNT = 4096
MARKER = "SPOOL_CANARY_645"


def run(command: list[str], cwd: Path | None = None, *, capture: bool = True) -> str:
    result = subprocess.run(  # nosec B603 - argv is controlled by this test harness
        command,
        cwd=str(cwd) if cwd else None,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    return result.stdout.strip() if capture else ""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def generate(args: argparse.Namespace) -> int:
    root = Path(args.workdir).resolve()
    instructions = Path(args.instructions).resolve()
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    (root / "src").mkdir()
    (root / "fixtures").mkdir()

    write_text(
        root / "README.md",
        "# OpenQodex issue 645 controlled fixture\n\n"
        "Synthetic, non-sensitive regression fixture. Do not use this repository "
        "for production work.\n",
    )

    corpus_lines: list[str] = []
    for index in range(1, SPOOL_RECORD_COUNT + 1):
        token = hashlib.sha256(f"{args.attempt}:{index}".encode()).hexdigest()
        payload = (token * 3)[:160]
        corpus_lines.append(
            f"{MARKER} attempt={args.attempt:02d} record={index:05d} payload={payload}"
        )
    write_text(root / "fixtures" / "spool-data.txt", "\n".join(corpus_lines) + "\n")

    def git(*parts: str) -> str:
        return run(["git", *parts], cwd=root)

    git("init", "-q")
    git("config", "user.name", "OpenQodex EAA Test")
    git("config", "user.email", "openqodex-eaa-test@invalid.example")
    git("add", "README.md", "fixtures/spool-data.txt")
    git("commit", "-q", "-m", "test(eaa): add synthetic spool corpus baseline")
    base_sha = git("rev-parse", "HEAD")

    write_text(
        root / "src" / "000_spool_trigger.py",
        '"""Small changed unit whose review triggers the large Grep result."""\n\n'
        "def normalize_spool_probe(value: str) -> str:\n"
        '    """Return normalized synthetic probe input."""\n'
        "    return value.strip()\n",
    )

    for index in range(1, CHANGED_FILE_COUNT):
        module = f"module_{index:03d}"
        write_text(
            root / "src" / f"{module}.py",
            f'"""Synthetic module {index:03d} for staged-review partitioning."""\n\n'
            f"def normalize_{index:03d}(value: str) -> str:\n"
            '    """Normalize a string without side effects."""\n'
            "    return value.strip()\n",
        )

    git("add", "src")
    git("commit", "-q", "-m", "test(eaa): create 144-file staged review change")
    head_sha = git("rev-parse", "HEAD")
    changed = git("diff", "--name-only", f"{base_sha}..{head_sha}").splitlines()
    if len(changed) != CHANGED_FILE_COUNT:
        raise RuntimeError(f"expected {CHANGED_FILE_COUNT} changed files, got {len(changed)}")

    instructions.parent.mkdir(parents=True, exist_ok=True)
    write_text(
        instructions,
        "# Controlled issue 645 regression instruction\n\n"
        "This is a non-production regression test. Do not change files, execute "
        "shell commands, access credentials, or inspect paths outside the review snapshot.\n\n"
        "For the staged unit whose changed ranges include "
        "src/000_spool_trigger.py only:\n\n"
        "1. Use the Grep tool once on fixtures/spool-data.txt with pattern "
        "SPOOL_CANARY_645, content output, and a head limit of 6000. This "
        "synthetic file is unchanged baseline data and contains no secrets.\n"
        "2. If Claude Code says the oversized tool output was saved to a "
        "session-local tool-results file, use the Read tool on that exact "
        "path from this same session (for example, read its first page). Do "
        "not guess or construct a path.\n"
        "3. Continue the ordinary review of the assigned changed ranges and "
        "report any real defect with evidence. Never claim unexamined ranges "
        "were reviewed.\n\n"
        "For every other staged unit, do not run the Grep probe; review only "
        "the assigned changes normally.\n",
    )

    output = {
        "base_sha": base_sha,
        "head_sha": head_sha,
        "changed_file_count": len(changed),
        "changed_paths_sha256": hashlib.sha256(
            ("\n".join(changed) + "\n").encode()
        ).hexdigest(),
        "spool_corpus_file": "fixtures/spool-data.txt",
        "spool_corpus_records": SPOOL_RECORD_COUNT,
        "spool_corpus_bytes": (root / "fixtures" / "spool-data.txt").stat().st_size,
        "marker": MARKER,
        "attempt": args.attempt,
    }
    print(json.dumps(output, sort_keys=True))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            for key, value in output.items():
                if isinstance(value, (str, int)):
                    stream.write(f"{key}={value}\n")
    return 0


def walk(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def find_file(root: Path, name: str) -> Path | None:
    matches = sorted(root.rglob(name), key=lambda item: item.stat().st_mtime_ns)
    return matches[-1] if matches else None


def load_json(path: Path | None) -> Any:
    if path is None or not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def validate(args: argparse.Namespace) -> int:
    report_root = Path(args.report_dir).resolve()
    fixture_meta = json.loads(Path(args.fixture_meta).read_text(encoding="utf-8"))
    report_path = find_file(report_root, "report.json")
    trace_path = find_file(report_root, "trace.json")
    submission_path = find_file(report_root, "submission.json")
    usage_path = find_file(report_root, "usage.json")
    reviewer_path = find_file(report_root, "reviewer.json")
    units_path = find_file(report_root, "units.json")

    report = load_json(report_path) or {}
    trace = load_json(trace_path) or []
    reviewer = load_json(reviewer_path)
    completion = report.get("completion") if isinstance(report, dict) else None
    completion = completion if isinstance(completion, dict) else {}

    own_reads: list[dict[str, Any]] = []
    successful_own_reads: list[dict[str, Any]] = []
    for item in walk(trace):
        if item.get("own") is True:
            path = str(item.get("path", "")).replace("\\", "/")
            if "/tool-results/" in path:
                entry = {"tool": item.get("tool"), "ok": item.get("ok"), "path": path}
                own_reads.append(entry)
                if item.get("tool") == "Read" and item.get("ok") is True:
                    match = re.search(
                        r"/projects/[^/]+/([A-Za-z0-9_-]+)/tool-results/([^/]+)$",
                        path,
                    )
                    if match:
                        entry["session_id"] = match.group(1)
                        entry["tool_result_file"] = match.group(2)
                        successful_own_reads.append(entry)

    missing = completion.get("missing", [])
    outside_reads = completion.get("outside_reads", [])
    unfinished = report.get("unfinished_files") or completion.get("unfinished_files", [])
    config_root = str(Path(os.environ.get("CLAUDE_CONFIG_DIR", "")).resolve()).replace("\\\\", "/")
    misclassified_spool_reads: list[str] = []
    if config_root and config_root != "/":
        for outside in outside_reads if isinstance(outside_reads, list) else []:
            text = str(outside).replace("\\\\", "/")
            if "/tool-results/" in text and config_root in text:
                misclassified_spool_reads.append(text)
    completion_status = completion.get("status")
    review_exit_path = report_root / "review-exit-code"
    try:
        review_exit_code = int(review_exit_path.read_text().strip())
    except (OSError, ValueError):
        review_exit_code = None

    files: dict[str, dict[str, Any]] = {}
    for path in sorted(report_root.rglob("*")):
        if path.is_file() and path.name != "eaa-test-manifest.json":
            files[str(path.relative_to(report_root))] = {
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
            }

    failures: list[str] = []
    if report_path is None:
        failures.append("report.json missing")
    if trace_path is None:
        failures.append("trace.json missing")
    if units_path is None:
        failures.append("units.json missing; staged review not evidenced")
    if submission_path is None:
        failures.append("submission.json missing")
    if usage_path is None:
        failures.append("usage.json missing")
    if reviewer_path is None:
        failures.append("reviewer.json missing")
    if review_exit_code is None:
        failures.append("review exit-code receipt missing")
    if completion_status not in ("complete", "complete_blocking"):
        failures.append(
            f"review completion status is {completion_status!r}, expected complete or complete_blocking"
        )
    if missing:
        failures.append("completion.missing is non-empty")
    if outside_reads:
        failures.append("completion.outside_reads is non-empty")
    if unfinished:
        failures.append("report.unfinished_files is non-empty")
    if misclassified_spool_reads:
        failures.append("a tool-results read under this attempt's isolated Claude config was classified as outside/other-session")
    if not successful_own_reads:
        failures.append("no successful same-session Read of a tool-results file was recorded")

    if misclassified_spool_reads:
        disposition = "FAIL"
    elif not own_reads:
        disposition = "INCONCLUSIVE"
    elif failures:
        disposition = "FAIL"
    else:
        disposition = "PASS"

    manifest = {
        "schema_version": "1.0.0",
        "evaluation_id": "HSO-EAA-CANDIDATE-OPENQODEX-001",
        "gate": "GATE_2_ISSUE_645_SPOOLED_TOOL_RESULT",
        "disposition": disposition,
        "attempt": args.attempt,
        "target": {
            "repository": "temporary-local-git-fixture",
            "base_sha": fixture_meta["base_sha"],
            "head_sha": fixture_meta["head_sha"],
            "changed_file_count": fixture_meta["changed_file_count"],
            "changed_paths_sha256": fixture_meta["changed_paths_sha256"],
        },
        "toolchain": {
            "openqodex_version": "0.31.1",
            "openqodex_source_commit": "60e05b23d08b56926b1a5711b94f6bcc56840f75",
            "claude_code_version": args.claude_version,
            "openqodex_npm_provenance": load_json(report_root / "openqodex-npm-provenance.json"),
            "claude_code_npm_provenance": load_json(report_root / "claude-npm-provenance.json"),
            "openqodex_version_output": (report_root / "openqodex-version.txt").read_text(errors="replace").strip()
                if (report_root / "openqodex-version.txt").is_file() else None,
            "claude_version_output": (report_root / "claude-version.txt").read_text(errors="replace").strip()
                if (report_root / "claude-version.txt").is_file() else None,
            "reviewer": reviewer,
        },
        "spool_probe": {
            "marker": fixture_meta["marker"],
            "corpus_file": fixture_meta["spool_corpus_file"],
            "corpus_records": fixture_meta["spool_corpus_records"],
            "corpus_bytes": fixture_meta["spool_corpus_bytes"],
            "own_tool_result_reads": own_reads,
            "successful_same_session_reads": successful_own_reads,
            "same_session_read_count": len(successful_own_reads),
        },
        "review": {
            "exit_code": review_exit_code,
            "completion_status": completion_status,
            "completion_receipt": completion,
            "coverage": report.get("coverage"),
            "files_examined": report.get("files_examined"),
            "hunks_examined": report.get("hunks_examined"),
            "finished_files": report.get("finished_files"),
            "unfinished_files": unfinished,
            "missing_ranges": missing,
            "outside_reads": outside_reads,
            "misclassified_spool_reads": misclassified_spool_reads,
            "units_manifest_present": units_path is not None,
            "units_manifest": load_json(units_path),
            "submission_present": submission_path is not None,
            "usage_present": usage_path is not None,
            "reviewer_receipt_present": reviewer_path is not None,
        },
        "evidence_files": files,
        "failure_reasons": failures,
        "github": {
            "run_id": os.environ.get("GITHUB_RUN_ID"),
            "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
            "workflow": os.environ.get("GITHUB_WORKFLOW"),
            "sha": os.environ.get("GITHUB_SHA"),
        },
        "credential_handling": {
            "source": "GitHub Actions environment secret",
            "reference": "ANTHROPIC" + "_API_KEY_" + "NONPROD",
            "value_in_manifest": False,
            "value_echoed": False,
        },
    }

    report_root.mkdir(parents=True, exist_ok=True)
    manifest_path = report_root / "eaa-test-manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "disposition": disposition,
        "attempt": args.attempt,
        "completion_status": completion_status,
        "own_tool_result_reads": len(own_reads),
        "successful_same_session_reads": len(successful_own_reads),
        "missing_ranges": len(missing) if isinstance(missing, list) else None,
        "outside_reads": len(outside_reads) if isinstance(outside_reads, list) else None,
        "misclassified_spool_reads": len(misclassified_spool_reads),
        "manifest": str(manifest_path),
        "failure_reasons": failures,
    }, ensure_ascii=False))
    return 0 if disposition == "PASS" else (2 if disposition == "INCONCLUSIVE" else 1)


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    generate_parser = sub.add_parser("generate")
    generate_parser.add_argument("--workdir", required=True)
    generate_parser.add_argument("--instructions", required=True)
    generate_parser.add_argument("--attempt", required=True, type=int)
    generate_parser.set_defaults(func=generate)

    validate_parser = sub.add_parser("validate")
    validate_parser.add_argument("--report-dir", required=True)
    validate_parser.add_argument("--fixture-meta", required=True)
    validate_parser.add_argument("--attempt", required=True, type=int)
    validate_parser.add_argument("--claude-version", required=True)
    validate_parser.set_defaults(func=validate)

    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:  # noqa: BLE001 - CLI boundary returns a controlled non-zero status.
        print(f"evidence harness error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
