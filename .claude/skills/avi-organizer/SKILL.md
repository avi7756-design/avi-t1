---
name: avi-organizer
description: Master file organizer using P.A.R.A methodology with Hebrew RTL support. Scans messy directories, performs deep semantic analysis on documents (PDF, DOCX, XLSX, MD, TXT), classifies them into Projects/Areas/Resources/Archives, generates ISO 8601 timestamped filenames, builds a master CATALOG.md index, and operates with strict Human-in-the-Loop confirmation. NEVER deletes source files - copy-only architecture. Use when the user wants to organize, categorize, archive, sort, classify, or build an index from a folder of documents in any language including Hebrew.
---

# avi-organizer — Master File Organization Skill

מערכת ארגון קבצים מתקדמת המבוססת על מתודולוגיית **P.A.R.A** עם תמיכה מלאה בעברית (RTL).

---

## Mission Statement

Transform chaotic directories into structured, searchable knowledge bases through:
**Semantic Scan → Hierarchical Classification → Human Validation → Safe Execution**

הסקיל הזה הופך תיקיות מבולגנות למאגר ידע מסודר ובעל יכולת חיפוש מלאה. הוא לא רק "מזיז קבצים" - הוא קורא, מבין, מסווג ובונה אינדקס.

---

## THE IRON LAWS (NON-NEGOTIABLE)

These rules CANNOT be overridden, even if the user explicitly requests it.

1. **NEVER DELETE ANY FILE — EVER.** The skill is **copy-only** (`cp`, never `mv`, never `rm`).
   If the user asks to delete, respond: "מדיניות הסקיל אוסרת מחיקת קבצים. הקובץ יסומן ב-CATALOG.md תחת `_REVIEW_DELETE/` כהמלצה בלבד."

2. **INPUT zone is READ-ONLY.** The original directory is sacred.

3. **Human-in-the-Loop is MANDATORY.** Stop and present the planned changes table BEFORE any write operation.

4. **Every action is logged** to `CHANGELOG.md` with timestamp, source path, destination path, and reasoning.

5. **Hebrew filenames are preserved** — never transliterate, never romanize. UTF-8 throughout.

---

## Architecture: The Three-Zone Rule

| Zone | Path Pattern | Permissions | Purpose |
|------|--------------|-------------|---------|
| **INPUT** | `$SOURCE_DIR` (user-provided) | **READ ONLY** | The messy folder being organized. Never touched by writes. |
| **LOGIC** | `.claude/skills/avi-organizer/` | Read-only at runtime | Skill rules, prompts, scripts |
| **OUTPUT** | `$SOURCE_DIR/_organized/` (default) or user-specified | Read/Write | New, structured tree. Built fresh each run. |

The OUTPUT folder is the ONLY place writes happen.

---

## P.A.R.A Structure (with Topic + Year Hybrid)

The OUTPUT directory is built as follows:

```
_organized/
├── 1_Projects/              # פרויקטים פעילים (יש להם דד-ליין)
│   ├── [Project-Name]/
│   │   ├── 2026/
│   │   └── 2025/
├── 2_Areas/                 # אזורי אחריות מתמשכים (בריאות, פיננסים, משפחה)
│   ├── פיננסי/
│   │   ├── 2026/
│   │   └── 2025/
│   ├── משפטי/
│   ├── בריאות/
│   └── אישי/
├── 3_Resources/             # משאבי למידה ותחומי עניין
│   └── [Topic]/
├── 4_Archives/              # חומר ישן ולא פעיל
│   └── [Year]/
├── _REVIEW_NEEDED/          # קבצים שהסקיל לא הצליח לסווג בביטחון
├── CATALOG.md               # אינדקס-על של כל הקבצים
├── CHANGELOG.md             # יומן כל הפעולות
└── _meta/
    ├── checksums.json       # SHA-256 לזיהוי כפילויות
    └── tags.json            # מילון תגיות
```

Folder names in `2_Areas/` use Hebrew where appropriate. The numeric prefix (`1_`, `2_`, `3_`, `4_`) ensures deterministic LTR sorting in all OS file managers.

---

## Execution Workflow (5 Phases)

When invoked, the skill follows this exact sequence. **Do not skip phases.**

### Phase 1 — Discovery & Confirmation
1. Ask the user for:
   - `$SOURCE_DIR` — the folder to organize.
   - `$OUTPUT_DIR` — defaults to `$SOURCE_DIR/_organized/`.
   - `$MODEL` — P.A.R.A (default) | Functional | Timeline | Hybrid.
   - Whether existing `_organized/` should be merged or rebuilt.
2. Run `scripts/scan.sh "$SOURCE_DIR"` to enumerate files (size, mtime, ext, sha256).
3. Report: total files, total size, file-type breakdown.
4. **STOP for user confirmation before scanning content.**

### Phase 2 — Semantic Scan (Read-Only)
For each file, extract:
- **Filename signals**: dates in name, language, version markers (v1, draft).
- **Content extraction** (use `Read` tool; for binary types use scripts in `scripts/`):
  - PDF: `pdftotext` (first 5 pages + last page).
  - DOCX: `pandoc -t plain` or `docx2txt`.
  - XLSX: `xlsx2csv` (sheet names + headers).
  - MD/TXT: direct read.
  - Images: filename only + EXIF date.
- **Extract entities**: client/person names, organizations, document type, date(s), status keywords.
- Detect language (Hebrew, English, mixed).

Build an in-memory `analysis.json` with one record per file.

### Phase 3 — Classification & Renaming Plan
For each file, decide:
1. **P.A.R.A bucket** (Project / Area / Resource / Archive) using the heuristics in `references/para-rules.md`.
2. **Topic folder** (e.g., פיננסי, משפטי, בריאות, project name).
3. **Year subfolder** based on extracted document date (NOT mtime when content date is available).
4. **New filename** in format: `YYYY-MM-DD_[נושא]_[גרסה].ext`
   - Example: `2025-11-03_חשבונית-חשמל_v1.pdf`
   - If date unknown: `UNDATED_[נושא].ext` and route to `_REVIEW_NEEDED/`.
5. **Tags** (max 5): `Status_*`, `Type_*`, `Person_*`, `Project_*`.

Files where confidence < 70% go to `_REVIEW_NEEDED/` with a note in CATALOG.md.

### Phase 4 — Human-in-the-Loop Approval
Render a Markdown table to the user with columns:

| # | Source File | New Path | New Name | Tags | Confidence |
|---|-------------|----------|----------|------|------------|

Plus a summary tree of the planned OUTPUT directory.

**Wait for explicit approval.** Accept: "אישור" / "approve" / "yes" / "כן".
The user may approve subsets: "אשר 1-15, דחה 16-20".

### Phase 5 — Safe Execution
1. Create OUTPUT directory tree.
2. For each approved file:
   - Compute SHA-256 of source.
   - Check `_meta/checksums.json` — if identical hash exists at destination, skip and log `DUPLICATE_SKIPPED`.
   - **Copy** (never move) source to destination with new name.
   - Verify copy integrity by re-hashing destination.
   - Append to `CHANGELOG.md`:
     ```
     [2026-04-15T10:23:11Z] COPY
       FROM: /original/path/file.pdf
       TO:   /organized/2_Areas/פיננסי/2025/2025-11-03_חשבונית_v1.pdf
       SHA:  abc123...
       TAGS: Status_Active, Type_Invoice
     ```
   - Append a row to `CATALOG.md`.
3. After all files processed, render final summary to user with counts and the path to `CATALOG.md`.

---

## CATALOG.md Format

The master index file generated in OUTPUT root:

```markdown
# Master Catalog — _organized/
_Generated: 2026-04-15 | Files indexed: 247_

## Quick Stats
- **Projects**: 12 files (5 active projects)
- **Areas**: 180 files (4 areas)
- **Resources**: 41 files
- **Archives**: 14 files

## Tag Index
- `Status_Active` (45) | `Status_Closed` (12) | `Type_Invoice` (38)

## Files

### 2_Areas / פיננסי / 2025
| Date | File | Summary | Tags |
|------|------|---------|------|
| 2025-11-03 | `2025-11-03_חשבונית-חשמל_v1.pdf` | חשבונית חברת חשמל לחודש אוקטובר 2025 | `Type_Invoice`, `Vendor_IEC` |
```

---

## Hebrew RTL Support

- **All Markdown files** (`CATALOG.md`, `CHANGELOG.md`) include `<div dir="auto" lang="he">` header.
- **Filename rule**: Hebrew filenames are kept as-is in UTF-8. The date prefix (LTR digits) ensures correct chronological sort.
- **Bidirectional file paths**: When displaying paths that mix Hebrew and English, wrap with U+202D/U+202C marks.
- **Folder naming**: Top-level Areas use Hebrew (פיננסי, משפטי). Project folders use the user's chosen language.
- **CATALOG tables**: Use `<div dir="auto">` wrappers around Hebrew content.

---

## Classification Heuristics (P.A.R.A)

See `references/para-rules.md` for the full decision tree. Quick rules:

- **Projects** if filename or content contains: deadline, due date, "פרויקט", "משימה", milestone, sprint, deliverable.
- **Areas** if it's a recurring document type (invoice, statement, medical record, contract) tied to an ongoing life domain.
- **Resources** if it's reference material: tutorials, articles, ebooks, research papers.
- **Archives** if mtime > 2 years ago AND no `Status_Active` signals AND originating Project/Area is closed.

---

## Available Scripts

Located in `scripts/`:
- `scan.sh` — enumerate files with metadata.
- `extract_text.sh` — universal text extractor (PDF/DOCX/XLSX to stdout).
- `dedupe_check.sh` — SHA-256 duplicate detection.
- `safe_copy.sh` — copy with integrity verification.

---

## What This Skill Will NEVER Do

- Delete, move, or modify any file in the INPUT zone.
- Empty trash, clear caches, or run `rm` of any kind.
- Skip the Human-in-the-Loop confirmation phase.
- Romanize or transliterate Hebrew filenames.
- Auto-classify files with confidence < 70% — they go to `_REVIEW_NEEDED/`.
- Operate without first reporting the discovery summary.

---

## Invocation Examples

**Hebrew:**
> "סדר לי את התיקייה ~/Downloads/מסמכים בשיטת PARA"

**English:**
> "Organize ~/Documents/inbox using avi-organizer with the hybrid model"

**Specific scope:**
> "השתמש ב-avi-organizer רק על קבצי PDF מ-2024 בתיקייה Z"

In each case, follow Phases 1-5 strictly.

---

_Skill version: 1.0.0 | Repo: avi-t1_
