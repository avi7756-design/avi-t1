---
name: avi-organizer
description: >
  Ultimate information architect and file organizer. Combines P.A.R.A, GTD,
  and 5S methodologies for intelligent file classification. Scans directories
  (local, Google Drive, OneDrive), performs deep semantic analysis, applies
  smart tagging, builds a Master Index with one-line summaries, generates an
  interactive HTML dashboard, and can produce an auto-sort Python script for
  future files. Copy-only architecture — NEVER deletes source files. Works
  across Claude Code, Claude.ai, and Claude Cowork. Use when the user wants
  to organize, categorize, archive, sort, classify, or build an index from
  files in any language including Hebrew.
---

# avi-organizer — Ultimate Information Architect

Transform chaotic directories into structured, searchable knowledge bases.
Not just "move files" — read, understand, classify, tag, index, and build
tools to maintain order over time.

---

## When to activate

- "Organize my Downloads folder"
- "סדר לי את התיקייה"
- "Build an index of all my documents"
- "Create a dashboard for my file archive"
- "Set up auto-sorting for new files"
- "Scan my Drive/OneDrive and classify everything"

---

## Iron laws (NON-NEGOTIABLE)

These rules CANNOT be overridden, even if the user explicitly requests it.

1. **NEVER DELETE ANY FILE — EVER.** Copy-only (`cp`, never `mv`, never `rm`).
   If the user asks to delete: "The skill policy prohibits deletion. The file will be flagged in CATALOG.md under `_REVIEW_DELETE/` as a recommendation only."

2. **INPUT zone is READ-ONLY.** The original directory is sacred.

3. **Human-in-the-Loop is MANDATORY.** Present the Master Plan for approval BEFORE any write.

4. **Every action is logged** to `CHANGELOG.md` with timestamp, paths, and reasoning.

5. **Filenames are preserved in their original language** — never transliterate, never romanize. UTF-8 throughout.

---

## Architecture: Three-Zone Rule

| Zone | Path | Permissions | Purpose |
|---|---|---|---|
| **INPUT** | `$SOURCE_DIR` (user-provided) | **READ ONLY** | The messy folder. Never touched. |
| **LOGIC** | `.claude/skills/avi-organizer/` | Read-only | Skill rules, scripts |
| **OUTPUT** | `$SOURCE_DIR/_organized/` or user-specified | Read/Write | New structured tree |

Supports local paths, Google Drive mount (`G:\`), and OneDrive sync folders.

---

## Methodologies

The skill draws from three proven systems:

### P.A.R.A (Primary)
- **Projects** — active work with a deadline
- **Areas** — ongoing life domains (finance, health, legal)
- **Resources** — reference material and learning
- **Archives** — inactive/completed items

### GTD (Supplementary)
- **Actionable vs Reference** — files tied to next-actions get `Status_Actionable` tag
- **Someday/Maybe** — low-priority items tagged `Status_Someday`
- **Waiting** — files pending external input tagged `Status_Waiting`

### 5S (Quality layer)
- **Sort** (Seiri) — separate needed from unneeded
- **Set in order** (Seiton) — a place for everything
- **Shine** (Seiso) — flag junk files (0 KB, temp, duplicates)
- **Standardize** (Seiketsu) — consistent naming: `YYYY-MM-DD_[topic]_[version].ext`
- **Sustain** (Shitsuke) — auto-sort script for future maintenance

---

## Output structure

```
_organized/
├── 1_Projects/              # Active projects with deadlines
│   └── [Project-Name]/[Year]/
├── 2_Areas/                 # Ongoing life domains
│   ├── financial/           # Invoices, statements, taxes
│   ├── legal/               # Contracts, agreements
│   ├── health/              # Medical records
│   └── personal/            # ID, certificates
├── 3_Resources/             # Reference material
│   └── [Topic]/
├── 4_Archives/              # Inactive/completed
│   └── [Year]/
├── _REVIEW_NEEDED/          # Confidence < 70%
├── _REVIEW_DELETE/          # Junk flagged for manual deletion
│   └── README.md            # Deletion script + file list
├── CATALOG.md               # Master Index with summaries
├── CHANGELOG.md             # Action log
├── dashboard.html           # Interactive visual dashboard
└── _meta/
    ├── checksums.json        # SHA-256 per file
    ├── tags.json             # Tag dictionary
    └── analysis.json         # Semantic scan results
```

---

## Workflow (7 Phases)

### Phase 1 — Interview and discovery

Ask the user 1-3 clarifying questions:

1. **Path** — what folder to scan? (local, Drive, OneDrive)
2. **Deliverables** — which outputs to build?
   - Master Index (CATALOG.md) — always
   - Interactive Dashboard (dashboard.html) — recommended
   - Auto-sort script (auto_sort.py) — optional
3. **Scope** — all files or specific types/dates only?

Then scan with `scripts/scan.sh "$SOURCE_DIR"` and report:

```
Scan complete:
  Total files: 247
  Total size: 1.8 GB
  Types: PDF (89), DOCX (45), XLSX (23), Images (52), Other (38)
  Junk (0 KB): 28 files
  Duplicates: 5 pairs
```

**STOP for user confirmation before deep scan.**

### Phase 2 — Semantic scan (read-only)

For each file, extract:
- **Content** — text from first pages (PDF/DOCX/XLSX via `scripts/extract_text.sh`)
- **Entities** — names, organizations, dates, amounts, status keywords
- **Language** — Hebrew, English, mixed
- **One-line summary** — concise description of what the file contains

Build `_meta/analysis.json` with one record per file.

### Phase 3 — Classification and tagging

For each file, assign:

1. **P.A.R.A bucket** — using `references/para-rules.md` decision tree
2. **Topic folder** — domain (financial, legal, health, project name)
3. **Year subfolder** — from document date (not file mtime)
4. **Standardized filename** — `YYYY-MM-DD_[topic]_[version].ext`
5. **Smart tags** (max 5):
   - `Type_*` — Invoice, Contract, Report, Script, Photo
   - `Status_*` — Active, Closed, Actionable, Waiting, Someday
   - `Person_*` — associated person/organization
   - `Project_*` — associated project
   - `Source_*` — Local, Drive, OneDrive

Files with confidence < 70% go to `_REVIEW_NEEDED/`.

### Phase 4 — Master Plan presentation

Display the full architecture plan visually:

```
Master Plan — C:\Users\Avi

Source: 247 files | Output: C:\Users\Avi\_organized\

Architecture:
_organized/
├── 1_Projects/ (12 files)
│   └── Five-Star-Stress-Test/2026/ (7 files)
├── 2_Areas/ (180 files)
│   ├── financial/ (89 files)
│   ├── legal/ (45 files)
│   └── health/ (46 files)
├── 3_Resources/ (41 files)
├── 4_Archives/ (14 files)
└── _REVIEW_DELETE/ (28 junk files)
```

Plus the detailed file table:

| # | Source | Destination | Tags | Summary | Confidence |
|---|---|---|---|---|---|
| 1 | fsst.py | 1_Projects/FSST/2026/ | Type_Script, Project_FSST | Five-star stress test calculator | 95% |

**STOP — ask: "Do you approve the Master Plan?"**
Accept: "approve" / "yes" / "אישור" / "כן"
User may approve subsets: "approve 1-15, skip 16-20"

### Phase 5 — Safe execution

1. Create OUTPUT directory tree
2. For each approved file:
   - SHA-256 of source
   - Dedupe check against `_meta/checksums.json`
   - **Copy** (never move) to destination
   - Verify integrity by re-hashing
   - Log to `CHANGELOG.md`
   - Add row to `CATALOG.md`
3. Write `_meta/tags.json` and `_meta/checksums.json`

### Phase 6 — Dashboard generation (if requested)

Generate `dashboard.html` — a self-contained interactive dashboard:

- File distribution chart (by bucket, type, year)
- Search/filter by filename, tags, or summary
- Quick stats panel (total files, size, duplicates found)
- Tag cloud visualization
- RTL support for Hebrew content
- Works offline — no external dependencies

The dashboard reads from `_meta/analysis.json` embedded in the HTML.

### Phase 7 — Auto-sort script (if requested)

Generate `auto_sort.py` — a watchdog script for future files:

- Monitors a folder (e.g., Downloads) for new files
- Auto-classifies using the same P.A.R.A rules
- Copies to the correct `_organized/` subfolder
- Updates CATALOG.md and checksums.json
- Runs as: `python auto_sort.py --watch ~/Downloads --output ~/\_organized/`
- Requires: `pip install watchdog`

---

## CATALOG.md format (Master Index)

```markdown
# Master Catalog
_Generated: 2026-06-30 | Files: 247 | Size: 1.8 GB_

## Quick Stats
| Bucket | Files | Size |
|---|---|---|
| 1_Projects | 12 | 450 MB |
| 2_Areas | 180 | 1.1 GB |
| 3_Resources | 41 | 200 MB |
| 4_Archives | 14 | 50 MB |

## Tag Index
Type_Invoice (38) | Type_Contract (12) | Status_Active (45) | Person_ClientX (8)

## Files by Section

### 2_Areas / financial / 2025
| Date | File | Summary | Tags |
|---|---|---|---|
| 2025-11-03 | invoice-electric.pdf | Electric bill October 2025, 450 NIS | Type_Invoice, Vendor_IEC |
```

Every file gets a **one-line summary** — not just the filename.

---

## Smart tagging system

Tags are stored in `_meta/tags.json`:

```json
{
  "2025-11-03_invoice-electric.pdf": {
    "tags": ["Type_Invoice", "Vendor_IEC", "Status_Active"],
    "summary": "Electric bill October 2025, 450 NIS",
    "confidence": 95,
    "source_path": "C:\\Users\\Avi\\invoice.pdf"
  }
}
```

Tags enable:
- Filter by type in dashboard
- Search by vendor/person in CATALOG.md
- Auto-sort rules in auto_sort.py

---

## Cloud path support

| Source | Path pattern | Scan method |
|---|---|---|
| Local | `C:\Users\...` or `~/...` | Direct filesystem |
| Google Drive | `G:\` mount or MCP `mcp__Google_Drive__*` | Mount or API |
| OneDrive | `C:\Users\Avi\OneDrive\` | Direct filesystem |
| Drive (web) | `https://drive.google.com/...` | MCP API only |

When scanning cloud-synced folders, flag files still syncing (0 KB placeholders).

---

## Hebrew RTL support

- All output files include `<div dir="auto" lang="he">` header
- Hebrew filenames preserved as-is in UTF-8
- Date prefix (LTR digits) ensures chronological sort
- Folder names use Hebrew where appropriate
- CATALOG tables use `dir="auto"` wrappers
- Dashboard renders correctly in RTL

---

## Available scripts

| Script | Purpose |
|---|---|
| `scripts/scan.sh` | Enumerate files with metadata (JSONL) |
| `scripts/extract_text.sh` | Universal text extractor (PDF/DOCX/XLSX) |
| `scripts/dedupe_check.sh` | SHA-256 duplicate detection |
| `scripts/safe_copy.sh` | Copy with integrity verification |

---

## What this skill NEVER does

- Delete, move, or modify files in the INPUT zone
- Skip Human-in-the-Loop confirmation
- Transliterate or romanize non-English filenames
- Auto-classify files with confidence < 70%
- Operate without first showing the discovery report
- Run `rm`, `mv`, or any destructive command

---

## Example invocations

**Full organization:**
> "Organize C:\Users\Avi using PARA with dashboard and auto-sort"

**Quick index:**
> "Just build a CATALOG.md for ~/Documents — no moving"

**Cloud scan:**
> "Scan my Google Drive folder and classify by PARA"

**Hebrew:**
> "סדר לי את התיקייה C:\Users\Avi בשיטת PARA עם דשבורד"

**Scoped:**
> "Organize only PDFs from 2024 in ~/Downloads"

---

_Skill version: 2.0.0 | Compatible: Claude Code, Claude.ai, Claude Cowork_
