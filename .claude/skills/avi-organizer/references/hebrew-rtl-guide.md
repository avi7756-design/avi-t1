# Hebrew & RTL Handling Guide

Technical guide for Hebrew and RTL handling in `avi-organizer`.

---

## 1. Encoding

- Always UTF-8, no exceptions.
- Filenames are kept as native UTF-8 strings — no transliteration.
- Shell scripts should set `LC_ALL=C.UTF-8`.

## 2. Filename Conventions

**Format:** `YYYY-MM-DD_[נושא בעברית]_[גרסה].ext`

- `2025-11-03_חשבונית-חשמל_v1.pdf` (correct)
- `2025-11-03_heshbonit-hashmal.pdf` (forbidden — transliterated)
- `חשבונית_2025-11-03.pdf` (forbidden — date not at start)

LTR digits at the start force chronological sort regardless of RTL content.

**Separators:**
- `-` (hyphen) inside the topic part: `חשבונית-חשמל`
- `_` (underscore) as field separator: `2025-11-03_חשבונית-חשמל_v1`

## 3. Folder Names

Top-level Area folders use Hebrew: `2_Areas/פיננסי/`
The numeric prefix (`1_`, `2_`, `3_`, `4_`) guarantees consistent sort order.

## 4. Markdown RTL

Wrap Hebrew content with directional hints:

```html
<div dir="rtl" lang="he">
<!-- Hebrew tables and content here -->
</div>
```

Mixed-language sections use `dir="auto"`.

## 5. Common Hebrew Document Type Keywords

| Hebrew | English | Bucket Hint |
|--------|---------|-------------|
| חשבונית | Invoice | Areas/פיננסי |
| קבלה | Receipt | Areas/פיננסי |
| דוח בנק | Bank Statement | Areas/פיננסי |
| חוזה | Contract | Areas/משפטי |
| הסכם | Agreement | Areas/משפטי |
| ייפוי כוח | Power of Attorney | Areas/משפטי |
| מרשם | Prescription | Areas/בריאות |
| בדיקה | Medical Test | Areas/בריאות |
| תעודה | Certificate | Areas/אישי |
| ארנונה | Property Tax | Areas/נדל״ן |
| ביטוח | Insurance | Areas/* |
| תלוש שכר | Pay Slip | Areas/קריירה |
| הצעת מחיר | Quote/Proposal | Projects |

## 6. Date Extraction in Hebrew

Common formats to normalize to ISO 8601 (YYYY-MM-DD):
- `15/04/2025` (DD/MM/YYYY)
- `15.4.25`
- `15 באפריל 2025`

If only month/year: use `YYYY-MM-01` and tag `Date_MonthOnly`.

## 7. Pitfalls

- Never use `tr` or `iconv` to "clean" Hebrew filenames.
- Always quote Hebrew paths in shell: `cp "$src" "$dst"`.
- Use `Read` tool, not `ls`, for file content inspection.
