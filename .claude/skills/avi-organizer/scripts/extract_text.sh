#!/usr/bin/env bash
# extract_text.sh — Universal text extractor for semantic analysis.
# READ-ONLY. Outputs plain text to stdout. Supports PDF, DOCX, XLSX, MD, TXT.
#
# Usage: extract_text.sh <file>

set -euo pipefail
export LC_ALL=C.UTF-8

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <file>" >&2
  exit 1
fi

FILE="$1"

if [[ ! -f "$FILE" ]]; then
  echo "Error: file not found: $FILE" >&2
  exit 2
fi

ext="${FILE##*.}"
ext_lc=$(echo "$ext" | tr '[:upper:]' '[:lower:]')

case "$ext_lc" in
  pdf)
    if command -v pdftotext >/dev/null 2>&1; then
      pdftotext -layout -f 1 -l 5 "$FILE" - || true
    else
      echo "[avi-organizer] pdftotext not installed; install poppler-utils" >&2
      exit 3
    fi
    ;;
  docx)
    if command -v pandoc >/dev/null 2>&1; then
      pandoc -t plain "$FILE" || true
    elif command -v docx2txt >/dev/null 2>&1; then
      docx2txt "$FILE" - || true
    else
      echo "[avi-organizer] need pandoc or docx2txt for .docx" >&2
      exit 3
    fi
    ;;
  xlsx|xls)
    if command -v xlsx2csv >/dev/null 2>&1; then
      xlsx2csv -a "$FILE" 2>/dev/null | head -n 50 || true
    elif command -v python3 >/dev/null 2>&1; then
      python3 -c "
import sys, openpyxl
wb = openpyxl.load_workbook('$FILE', read_only=True, data_only=True)
for sheet in wb.sheetnames:
    print(f'--- Sheet: {sheet} ---')
    ws = wb[sheet]
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i >= 20: break
        print(' | '.join(str(c) if c is not None else '' for c in row))
" 2>/dev/null || echo "[avi-organizer] cannot read xlsx" >&2
    fi
    ;;
  md|txt|csv|json|yaml|yml|html|htm|log)
    head -c 20000 "$FILE"
    ;;
  *)
    if file "$FILE" 2>/dev/null | grep -qi text; then
      head -c 20000 "$FILE"
    else
      echo "[avi-organizer] unsupported binary type: $ext" >&2
      exit 4
    fi
    ;;
esac
