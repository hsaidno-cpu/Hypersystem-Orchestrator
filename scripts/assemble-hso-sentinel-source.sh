#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE_DIR="$REPO_ROOT/proposals/hso-sentinel"
OUTPUT="$SOURCE_DIR/source-package-v0.1.1.tar.gz"
EXPECTED_SHA256="f9012187d29a7300912c774f242c829cefffb70ca6c3c837e01e1a1b377c710f"

PARTS=(
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.00"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.01"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.02"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.03"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.04"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.05"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.06"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.07.00"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.07.01"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.07.02"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.07.03"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.07.04"
  "$SOURCE_DIR/source-package-v0.1.1.tar.gz.b64.07.05"
)

TMP_B64="$(mktemp)"
TMP_ARCHIVE="$(mktemp)"
cleanup() { rm -f "$TMP_B64" "$TMP_ARCHIVE"; }
trap cleanup EXIT

for part in "${PARTS[@]}"; do
  [[ -s "$part" ]] || { echo "Missing/empty source fragment: $part" >&2; exit 2; }
  cat "$part" >> "$TMP_B64"
done

base64 --decode "$TMP_B64" > "$TMP_ARCHIVE"
ACTUAL_SHA256="$(sha256sum "$TMP_ARCHIVE" | awk '{print $1}')"
if [[ "$ACTUAL_SHA256" != "$EXPECTED_SHA256" ]]; then
  echo "Source archive digest mismatch: expected $EXPECTED_SHA256, got $ACTUAL_SHA256" >&2
  exit 3
fi

tar -tzf "$TMP_ARCHIVE" >/dev/null
install -m 0644 "$TMP_ARCHIVE" "$OUTPUT"
echo "Verified source archive: $OUTPUT"
echo "SHA-256: $ACTUAL_SHA256"
