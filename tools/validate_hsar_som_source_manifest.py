#!/usr/bin/env python3
"""Validate the pinned HSAR-SOM source-attestation manifest without network access."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.hsar_som_source_attestation_collector import DEFAULT_MANIFEST, validate_source_manifest

if __name__ == "__main__":
    value = json.loads(DEFAULT_MANIFEST.read_text(encoding="utf-8"))
    validate_source_manifest(value)
    print(json.dumps({
        "status": "VALID",
        "source_count": len(value["sources"]),
        "manifest_revision": value["manifest_revision"],
        "canonical_sources_only": True
    }, indent=2))
