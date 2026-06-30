---
name: drive-linked-index
description: >
  Build a professionally formatted Word document (DOCX) where every document
  reference is a clickable hyperlink to Google Drive or OneDrive. Scans a
  cloud folder, maps references to share links, and produces a document with
  embedded hyperlinks, a reference table with one-line summaries, and a
  master folder link. Supports both RTL (Hebrew/Arabic) and LTR (English).
  Can also generate an interactive HTML index view alongside the DOCX.
  Works across Claude Code, Claude.ai, and Claude Cowork.
  Use when the user wants to create an index, catalog, table of contents,
  or reference document linking to files stored in Google Drive or OneDrive.
---

# drive-linked-index

Build a linked index document where every reference is a clickable Google Drive
hyperlink. Designed for legal, financial, or organizational use cases where
documents need to be shared by link rather than attachment.

---

## When to activate

Trigger phrases (any language):

- "Build a linked index from my Drive folder"
- "Create a document with clickable links to my Drive files"
- "Make a reference table with Drive hyperlinks"
- "Prepare a document package for my lawyer / accountant / court"
- "בנה לי אינדקס מקושר לתיקייה ב-Drive"
- "תקשר את המסמכים לקבצים ב-Drive"

---

## Iron laws (NON-NEGOTIABLE)

1. **Full URLs only** — every link must be `https://drive.google.com/...` (webViewLink). NEVER use local paths (`C:\...`, `/Users/...`).
2. **Never modify Drive files** — read-only access. Never delete, move, or edit files in Google Drive.
3. **Permission warning** — if the folder is shared as "editor", warn the user to switch to "viewer" to prevent modification of evidence. Do NOT stop — continue building.
4. **Correct text direction** — RTL documents use `w:bidi`, `w:rtl`, `w:bidiVisual` on all paragraphs and tables. LTR documents use standard left alignment.
5. **Human-in-the-Loop** — show the mapping table for user approval before building the final document.
6. **Dual format** — always produce DOCX (editable) and attempt PDF (clickable links on any device) when tools are available.

---

## Multi-environment architecture

The skill adapts to whatever Claude environment is available:

| Environment | Drive scanning | Document generation | Notes |
|---|---|---|---|
| **Claude Code** (CLI/Web) | Google Drive MCP tools | Python `python-docx` directly | Full automated pipeline |
| **Claude.ai** (Chat) | User pastes links manually | Generate Python script for user to run, or Artifact | Step-by-step guidance |
| **Claude Cowork** | Drive integration if connected, else manual | Available document tools | Depends on integrations |

### Fallback strategy

```
Is Google Drive MCP available?
  +-- Yes -> Auto-scan (Phase 2A)
  +-- No  -> Ask user for links manually (Phase 2B)

Is python-docx available?
  +-- Yes -> Build DOCX directly (Phase 4A)
  +-- No  -> Generate downloadable Python script + instructions (Phase 4B)
```

---

## Workflow (6 phases)

### Phase 1 — Input and validation

Ask the user:

1. **Base document** — the narrative text (timeline, letter, report) to link. File or pasted text.
2. **Google Drive folder** — link to the folder where supporting documents are uploaded.
3. **Output filename** — default: `linked-index_YYYY-MM-DD`.
4. **Document language** — default: detect from input. Use `rtl` for Hebrew/Arabic, `ltr` for English and other LTR languages.

Validate:
- The Drive link is valid (starts with `https://drive.google.com/drive/folders/`).
- The user confirms files are already uploaded (this skill does NOT upload files).

### Phase 2A — Automatic Drive scan (when MCP is available)

1. Use `mcp__Google_Drive__search_files` or `mcp__Google_Drive__list_recent_files` to scan the folder.
2. For each file, extract:
   - `name` — filename
   - `webViewLink` — the clickable full URL
   - `mimeType` — file type
   - `parents` — subfolder
   - `sharingStatus` — sharing permissions
3. **Check permissions:** if anyone with the link = `editor`:
   ```
   WARNING: The folder is shared as "editor" — anyone with the link can
   modify or delete documents. Strongly recommend changing to "viewer"
   in Google Drive sharing settings before sending the index.
   ```
4. Build mapping list: `filename <-> Drive link`.

### Phase 2B — Manual input (when MCP is unavailable)

Ask the user:
> "Paste a table with two columns: **filename** and **Drive link**.
> You can also paste a list of links and I'll map them to the text."

Accept any format: table, list, CSV, JSON — parse to uniform format.

### Phase 3 — Map references to links

1. Scan the base document and identify every document reference:
   - Patterns: `"Document 1"`, `"Appendix A"`, `"Invoice from 15.3.24"`, `"see attached letter"`, `"מסמך 3"`, `"נספח א'"`
   - Serial numbers, filenames, document descriptions
2. Build mapping table:

| # | Reference in text | Drive file | Link | Confidence |
|---|---|---|---|---|
| 1 | "Document 1 - Invoice" | `2024-03-15_invoice.pdf` | `https://drive.google.com/file/d/abc123/view` | 95% |
| 2 | "Appendix C" | `appendix-c-contract.pdf` | `https://drive.google.com/file/d/def456/view` | 80% |
| 3 | "The letter from May" | ??? | — | _REVIEW_ |

3. References with confidence < 70% -> mark as `_REVIEW_` and present to user for manual matching.

**STOP for user approval** before proceeding to Phase 4.

### Phase 4A — Build Word document (when tools are available)

Build DOCX with three sections:

**Section 1 — Linked narrative text**
- Copy the original text.
- Every mapped reference becomes a **blue underlined hyperlink** to its Drive file.
- Maintain correct text direction (RTL/LTR) throughout.

**Section 2 — Document reference table**
- Columns: #, Reference, Filename (hyperlink), Subfolder, Type, Date
- For RTL: first column on the right (`w:bidiVisual`).
- Filename column = clickable blue hyperlink.

**Section 3 — Master folder header**
- At the top: "Open all documents in one folder:" + hyperlink to the main Drive folder.

Use the reference script at `references/docx-rtl-template.py` for DOCX generation.
Pass `--direction rtl` or `--direction ltr` based on the document language.

### Phase 4B — Generate Python script (when tools are unavailable)

If DOCX cannot be built directly:
1. Generate a complete Python script using `python-docx` for the user to download and run.
2. Include `requirements.txt`: `python-docx>=0.8.11`.
3. The script accepts JSON mapping input and produces a fully formatted DOCX.

### Phase 5 — Visual verification

1. **Validate links** — confirm every URL starts with `https://drive.google.com/` (not a local path).
2. **Check direction** — table column order (first column right for RTL), paragraph alignment.
3. **Check link style** — blue + underline (standard hyperlink style).
4. **Generate PDF** — convert DOCX to PDF via `libreoffice --convert-to pdf` or available tool.
5. **Validate PDF** — confirm links are clickable in PDF.

### Phase 6 — Deliver to user

Present:
```
Index document ready!

DOCX (editable): [path/link]
PDF  (for sending): [path/link]

Summary:
- 15 documents linked
- 2 references need manual review (highlighted)
- Reminder: change folder permission to "viewer" before sending

Main folder link: [URL]
```

---

## Reference table format

The reference table in the output document follows this structure:

| # | Reference | Filename (link) | Summary | Subfolder | Type | Date |
|---|---|---|---|---|---|---|
| 1 | Invoice Oct 2024 | [invoice-10-2024.pdf](https://drive.google.com/...) | Electric bill, 450 NIS | financial/2024 | PDF | 2024-10-15 |
| 2 | Lease agreement | [lease-2024.pdf](https://drive.google.com/...) | 3-year lease, Apt 4B | legal/2024 | PDF | 2024-01-01 |

Every file gets a **one-line summary** for quick scanning.
For RTL documents (Hebrew/Arabic), headers and column order are mirrored.

---

## Cloud storage support

| Source | URL pattern | Scan method |
|---|---|---|
| Google Drive | `https://drive.google.com/drive/folders/...` | MCP `mcp__Google_Drive__*` tools |
| OneDrive | `https://onedrive.live.com/...` or SharePoint | MCP `mcp__Microsoft_365__*` tools |
| Local mount | `G:\` (Drive) or `OneDrive\` folder | Direct filesystem scan |

When OneDrive/SharePoint is the source, use `mcp__Microsoft_365__sharepoint_search`
to list files and extract share links. The same mapping and DOCX workflow applies.

---

## Optional: HTML index view

When requested, generate a self-contained `index.html` alongside the DOCX:
- Clickable file list with Drive/OneDrive links
- Search/filter by filename or reference
- File type distribution chart
- RTL support for Hebrew content
- Works offline — no external dependencies

---

## What this skill NEVER does

- Use local paths (`C:\`, `/Users/`) as links — only `https://drive.google.com/`.
- Modify / delete / move files in Google Drive.
- Skip sharing permission validation.
- Produce RTL when document language is LTR, or vice versa.
- Skip user approval (Phase 3 -> Phase 4).
- Send the document by email without explicit user approval.

---

## Example invocations

**English — Claude Code:**
> "Build a linked index from my Drive folder for these court documents: [URL]"

**English — Claude.ai:**
> "I have 12 documents in Drive. Build a Word doc with a table where each row links to a file."

**Hebrew — any environment:**
> "בנה לי אינדקס מקושר למסמכי ההשתלשלות מתיקיית ה-Drive הזו: [URL]"

**Minimal:**
> "Link the appendices in this letter to the Drive files"

---

## Files in this skill

| File | Purpose |
|---|---|
| `SKILL.md` | This file — workflow and rules |
| `references/docx-rtl-template.py` | Python script for DOCX generation (RTL + LTR) |
| `references/mapping-example.json` | Sample mapping JSON (Hebrew) |
| `references/mapping-example-ltr.json` | Sample mapping JSON (English) |
| `requirements.txt` | Python dependencies |

---

_Skill version: 2.1.0 | Compatible: Claude Code, Claude.ai, Claude Cowork_
