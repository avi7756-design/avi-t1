#!/usr/bin/env bash
# scan.sh — Enumerate files in a directory with metadata for avi-organizer.
# READ-ONLY operation. Outputs JSONL to stdout, one file per line.
#
# Usage: scan.sh <directory>

set -euo pipefail
export LC_ALL=C.UTF-8

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <directory>" >&2
  exit 1
fi

SOURCE_DIR="$1"

if [[ ! -d "$SOURCE_DIR" ]]; then
  echo "Error: directory not found: $SOURCE_DIR" >&2
  exit 2
fi

EXCLUDES=(
  -path '*/_organized' -prune -o
  -path '*/.git' -prune -o
  -path '*/node_modules' -prune -o
  -path '*/.cache' -prune -o
)

find "$SOURCE_DIR" "${EXCLUDES[@]}" -type f -print0 |
while IFS= read -r -d '' file; do
  size=$(stat -c%s "$file" 2>/dev/null || stat -f%z "$file")
  mtime=$(stat -c%Y "$file" 2>/dev/null || stat -f%m "$file")
  ext="${file##*.}"
  sha=$(sha256sum "$file" 2>/dev/null | awk '{print $1}' || shasum -a 256 "$file" | awk '{print $1}')
  esc_path=$(printf '%s' "$file" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))')
  printf '{"path":%s,"size":%s,"mtime":%s,"ext":"%s","sha256":"%s"}\n' \
    "$esc_path" "$size" "$mtime" "$ext" "$sha"
done
