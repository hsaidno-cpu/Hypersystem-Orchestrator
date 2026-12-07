#!/usr/bin/env bash
set -euo pipefail

repo_root="$(git rev-parse --show-toplevel)"
commit="${GITHUB_SHA:-HEAD}"
source_date_epoch="$(git -C "$repo_root" show -s --format=%ct "$commit")"
tmp_root="$(mktemp -d)"
trap 'rm -rf "$tmp_root"' EXIT

for variant in a b; do
  source_dir="$tmp_root/source-$variant"
  target_dir="$tmp_root/target-$variant"
  mkdir -p "$source_dir"

  git -C "$repo_root" archive "$commit" | tar -x -C "$source_dir"

  (
    cd "$source_dir"
    export SOURCE_DATE_EPOCH="$source_date_epoch"
    export CARGO_INCREMENTAL=0
    export RUSTFLAGS="--remap-path-prefix=$source_dir=."
    cargo build \
      --workspace \
      --locked \
      --offline \
      --release \
      --target-dir "$target_dir"
  )
done

binary_a="$tmp_root/target-a/release/hso-rust-foundation"
binary_b="$tmp_root/target-b/release/hso-rust-foundation"

test -s "$binary_a"
test -s "$binary_b"
cmp --silent "$binary_a" "$binary_b"
sha256sum "$binary_a" "$binary_b"
printf '%s\n' "reproducible_build=PASS"
