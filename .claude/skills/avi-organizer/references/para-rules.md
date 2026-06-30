# P.A.R.A Classification Rules — Decision Tree

Reference document for classification decisions in `avi-organizer`.

---

## The Four Buckets

### 1 Projects
**Definition:** A series of tasks linked to a goal, with a deadline.

**Signals:**
- Explicit deadline / due date
- Project codename, sprint number, milestone
- Words: `proposal`, `draft`, `roadmap`, `הצעה`, `תוכנית עבודה`, `פרויקט`
- Active status: `WIP`, `In Progress`, `בעבודה`, `פעיל`
- Versioned drafts: v1, v2

### 2 Areas
**Definition:** A sphere of activity with a standard to be maintained over time. No end date.

**Standard Area Folders (Hebrew defaults):**
- `פיננסי` — חשבוניות, דוחות בנק, הלוואות, ביטוחים, מסים
- `משפטי` — חוזים, הסכמים, צוואות, ייפויי כוח
- `בריאות` — בדיקות, מרשמים, ביטוח רפואי
- `אישי` — תעודות, מסמכי זהות
- `נדל״ן` — חוזי שכירות, ארנונה, ועד בית
- `רכב` — ביטוח, רישוי, טיפולים
- `קריירה` — קורות חיים, אישורי העסקה, תלושי שכר

### 3 Resources
**Definition:** A topic or theme of ongoing interest. Reference material.

**Signals:**
- Tutorials, courses, ebooks, articles, research papers
- "How to" guides, cheat sheets
- Industry reports not tied to a personal project

### 4 Archives
**Definition:** Inactive items from the other three categories.

**Trigger conditions (ALL must be true):**
- File mtime > 24 months ago, OR explicitly marked as closed
- No `Status_Active` tags detected
- The originating Project is completed, OR the Area is no longer relevant

---

## Decision Tree

```
START
  |
Is the file part of a finished/old item (>2yr, closed)?
  YES -> 4_Archives/[year]/
  NO  |

Does it have a deadline or active project marker?
  YES -> 1_Projects/[project-name]/[year]/
  NO  |

Is it a recurring document for an ongoing life domain?
  YES -> 2_Areas/[domain]/[year]/
  NO  |

Is it reference/learning material?
  YES -> 3_Resources/[topic]/
  NO  |

Confidence < 70%?
  -> _REVIEW_NEEDED/ + flag in CATALOG.md
```

---

## Confidence Scoring

| Signal | Weight |
|--------|--------|
| Explicit date in filename | +20 |
| Recognized document type keyword | +25 |
| Recognized entity (vendor, person, project) | +20 |
| Content language matches expected | +10 |
| File extension matches typical for bucket | +10 |
| Multiple supporting signals | +15 |

Threshold: >=70 = auto-classify, <70 = _REVIEW_NEEDED/.

---

## Edge Cases

- **Cross-bucket files**: place in Projects, link from Areas in CATALOG.md.
- **Year boundary docs**: use document date, not arrival date.
- **Multilingual filenames**: preserve original language.
- **No date anywhere**: use `UNDATED_` prefix and route to `_REVIEW_NEEDED/`.

---

## GTD Integration (Supplementary Tags)

When classifying, also assign GTD-style status tags:

| Signal | Tag | Meaning |
|---|---|---|
| Has a next-action or deadline | `Status_Actionable` | Requires action |
| Waiting for external input | `Status_Waiting` | Blocked on someone |
| Low priority, "someday" | `Status_Someday` | Not urgent |
| Pure reference, no action | `Status_Reference` | Lookup only |
| Completed/delivered | `Status_Closed` | Done |

---

## 5S Quality Layer

Apply 5S principles during classification:

| 5S Step | Application |
|---|---|
| **Sort** (Seiri) | Separate real files from junk (0 KB, temp, broken) |
| **Set in order** (Seiton) | Assign each file to exactly one P.A.R.A bucket |
| **Shine** (Seiso) | Flag duplicates, empty files, orphans in `_REVIEW_DELETE/` |
| **Standardize** (Seiketsu) | Apply `YYYY-MM-DD_[topic]_[version].ext` naming |
| **Sustain** (Shitsuke) | Generate auto-sort script for ongoing maintenance |
