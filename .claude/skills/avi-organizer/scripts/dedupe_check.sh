#!/usr/bin/env bash
# dedupe_check.sh — Check whether a file's content already exists in the OUTPUT tree.
# READ-ONLY. Echoes "DUPLICATE <existing_path>" or "UNIQUE".
#
# Usage: dedupe_check.sh <file> <output_root>

set -euo pipefail
export LC_ALL=C.UTF-8

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <file> <output_root>" >&2
  exit 1
fi

FILE="$1"
OUT_ROOT="$2"
META="$OUT_ROOT/_meta/checksums.json"

target_hash=$(sha256sum "$FILE" 2>/dev/null | awk '{print $1}' || shasum -a 256 "$FILE" | awk '{print $1}')

if [[ -f "$META" ]]; then
  match=$(python3 -c "
import json, sys
try:
    data = json.load(open('$META'))
except Exception:
    sys.exit(0)
for path, h in data.items():
    if h == '$target_hash':
        print(path); sys.exit(0)
")
  if [[ -n "$match" ]]; then
    echo "DUPLICATE $match"
    exit 0
  fi
fi

echo "UNIQUE $target_hash"
