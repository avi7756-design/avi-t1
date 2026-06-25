#!/usr/bin/env bash
# safe_copy.sh — Copy a file with SHA-256 integrity verification.
# NEVER moves, NEVER deletes the source.
#
# Usage: safe_copy.sh <source> <destination>
# Exits 0 on verified copy, non-zero on any mismatch.

set -euo pipefail
export LC_ALL=C.UTF-8

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <source> <destination>" >&2
  exit 1
fi

SRC="$1"
DST="$2"

if [[ ! -f "$SRC" ]]; then
  echo "[avi-organizer] source missing: $SRC" >&2
  exit 2
fi

if [[ -e "$DST" ]]; then
  echo "[avi-organizer] destination exists, refusing to overwrite: $DST" >&2
  exit 3
fi

mkdir -p "$(dirname "$DST")"

src_hash=$(sha256sum "$SRC" 2>/dev/null | awk '{print $1}' || shasum -a 256 "$SRC" | awk '{print $1}')

cp -p "$SRC" "$DST"

dst_hash=$(sha256sum "$DST" 2>/dev/null | awk '{print $1}' || shasum -a 256 "$DST" | awk '{print $1}')

if [[ "$src_hash" != "$dst_hash" ]]; then
  echo "[avi-organizer] CHECKSUM MISMATCH after copy! src=$src_hash dst=$dst_hash" >&2
  exit 4
fi

echo "OK $src_hash $DST"
