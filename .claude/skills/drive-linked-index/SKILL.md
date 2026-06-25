---
name: drive-linked-index
description: >
  Universal skill for building a linked Word/PDF index document where every document
  reference is a clickable hyperlink to Google Drive. Scans a Drive folder, extracts
  share links, and produces a professionally formatted RTL Hebrew document (DOCX + PDF)
  with three sections: narrative text with embedded links, a reference table, and a
  master folder link. Works across Claude Code, Claude.ai, and Claude Cowork.
  Use when the user wants to create an index, catalog, table of contents, or reference
  document that links to files stored in Google Drive — especially for legal, financial,
  or organizational use cases in Hebrew.
---

# drive-linked-index — בונה אינדקס מקושר ל-Google Drive

סקיל אוניברסלי ליצירת מסמך Word/PDF מקצועי שבו **כל הפניה למסמך היא היפר-לינק כחול לחיץ** שנפתח ישירות מ-Google Drive.

מיועד לשליחה במייל — הנמען פותח כל מסמך בלחיצה, בלי לצרף קבצים כבדים.

---

## 🎯 מתי להפעיל את הסקיל

- "בנה לי אינדקס מקושר לתיקייה ב-Drive"
- "תקשר את המסמכים בהשתלשלות לקבצים ב-Drive"
- "צור טבלת מפתח עם לינקים לכל הקבצים"
- "הכן חבילת מסמכים לעורך דין / רואה חשבון / בית משפט"
- "Build a linked document index from my Google Drive folder"

---

## 🛡️ חוקי ברזל (NON-NEGOTIABLE)

1. **קישורים מלאים בלבד** — כל לינק חייב להיות `https://drive.google.com/...` (webViewLink), **לעולם לא** נתיב מקומי (`C:\...` / `/Users/...`).
2. **לעולם לא למחוק או לשנות קבצים** בתיקיית ה-Drive — קריאה בלבד.
3. **התראת הרשאות** — אם התיקייה משותפת כ"עורך" (`editor`), התרע למשתמש שנדרש לשנות ל-**"צופה"** (`viewer`) כדי למנוע שינוי/מחיקה של ראיות. **אל תעצור** — המשך לבנות.
4. **RTL מלא** — כל המסמך כולל טבלאות חייב להיות מימין לשמאל (`bidi`, `rtl`, `bidiVisual`).
5. **Human-in-the-Loop** — הצג את טבלת הקישורים לאישור לפני יצירת המסמך הסופי.
6. **שני פורמטים** — תמיד הפק גם DOCX (לעריכה) וגם PDF (לשליחה — לינקים לחיצים בכל מכשיר).

---

## 🏗️ ארכיטקטורה: תאימות רב-סביבתית

הסקיל מתוכנן לעבוד בכל סביבת Claude:

| סביבה | כלי סריקת Drive | כלי יצירת מסמך | הערות |
|--------|-----------------|----------------|-------|
| **Claude Code** (CLI/Web) | `mcp__Google_Drive__search_files`, `mcp__Google_Drive__list_recent_files`, `mcp__Google_Drive__get_file_metadata` | Python `python-docx` / Bash `pandoc` | גישה מלאה לכלי MCP |
| **Claude.ai** (Chat) | Google Drive MCP (אם מחובר) או קלט ידני מהמשתמש | יצירת קוד Python שהמשתמש מריץ, או Artifact | המשתמש מעתיק-מדביק קישורים |
| **Claude Cowork** | Google Drive Integration | יצירת מסמך דרך כלים זמינים | תלוי באינטגרציות הזמינות |

### אסטרטגיית Fallback

```
האם Google Drive MCP זמין?
  ├─ כן → סרוק אוטומטית (Phase 2A)
  └─ לא → בקש מהמשתמש להדביק קישורים ידנית (Phase 2B)

האם python-docx / pandoc זמינים?
  ├─ כן → בנה DOCX ישירות (Phase 4A)
  └─ לא → ייצר קוד Python להורדה + הוראות הרצה (Phase 4B)
```

---

## 🔄 תהליך ביצוע (6 פאזות)

### Phase 1 — קליטת קלט ואימות

שאל את המשתמש:

1. **מסמך הבסיס** — טקסט "השתלשלות אירועים" / מכתב / כל מסמך שצריך לקשר (קובץ או טקסט ישיר).
2. **תיקיית Google Drive** — קישור לתיקייה שבה כל המסמכים התומכים כבר מועלים.
3. **שם קובץ פלט** — ברירת מחדל: `אינדקס-מקושר_YYYY-MM-DD`.
4. **שפת מסמך** — ברירת מחדל: עברית (RTL).

אמת:
- שקישור ה-Drive תקין (מתחיל ב-`https://drive.google.com/drive/folders/`).
- שהמשתמש מאשר שהקבצים כבר מועלים (הסקיל **לא מעלה** קבצים).

### Phase 2A — סריקת Drive אוטומטית (כש-MCP זמין)

1. השתמש ב-`mcp__Google_Drive__search_files` או `mcp__Google_Drive__list_recent_files` כדי לסרוק את התיקייה.
2. לכל קובץ, שלוף:
   - `name` — שם הקובץ
   - `webViewLink` — הקישור הלחיץ המלא
   - `mimeType` — סוג הקובץ
   - `parents` — תיקיית משנה
   - `sharingStatus` — הרשאת שיתוף
3. **בדוק הרשאות:** אם כל מי שיש לו קישור = `editor`:
   ```
   ⚠️ התראת אבטחה: התיקייה משותפת כ"עורך" — כל מי שיקבל את הלינק יוכל
   לשנות/למחוק מסמכים. מומלץ מאוד לשנות ל"צופה" (Viewer) בהגדרות השיתוף
   של Google Drive לפני שליחת האינדקס.
   ```
4. בנה רשימת מיפוי: `שם קובץ ↔ קישור Drive`.

### Phase 2B — קלט ידני (כש-MCP לא זמין)

בקש מהמשתמש:
> "הדבק טבלה עם שני עמודות: **שם הקובץ** ו**קישור ה-Drive** שלו.
> אפשר גם להדביק את כל הקישורים ברשימה ואני אמפה אותם לטקסט."

קבל בכל פורמט: טבלה, רשימה, CSV, JSON — ופרסר לפורמט אחיד.

### Phase 3 — מיפוי אזכורים ← קישורים

1. סרוק את מסמך הבסיס ("השתלשלות") וזהה כל אזכור של מסמך:
   - דפוסים: `"מסמך 1"`, `"נספח א'"`, `"חשבונית מ-15.3.24"`, `"ראו מכתב מצורף"`, `"Document 3"`
   - מספרים סדרתיים, שמות קבצים, תיאורי מסמכים
2. בנה טבלת מיפוי:

| # | אזכור בטקסט | → קובץ ב-Drive | קישור | ביטחון |
|---|-------------|---------------|-------|--------|
| 1 | "מסמך 1 - חשבונית" | `2024-03-15_חשבונית.pdf` | `https://drive.google.com/file/d/abc123/view` | 95% |
| 2 | "נספח ג'" | `נספח-ג-חוזה.pdf` | `https://drive.google.com/file/d/def456/view` | 80% |
| 3 | "המכתב מחודש מאי" | ??? | — | _REVIEW_ |

3. אזכורים עם ביטחון < 70% → סמן כ-`_REVIEW_` והצג למשתמש להתאמה ידנית.

**⏸️ עצור לאישור המשתמש** לפני המשך לפאזה 4.

### Phase 4A — בניית מסמך Word (כשכלים זמינים)

בנה DOCX עם שלושה חלקים:

#### חלק א' — טקסט ההשתלשלות המקושר
- העתק את הטקסט המקורי.
- כל אזכור שמופה → הפוך ל**היפר-לינק כחול מודגש** (`<a href="https://drive.google.com/...">`).
- שמור עיצוב RTL מלא.

#### חלק ב' — טבלת מפתח מסמכים
```
┌──────────────┬─────────────────────┬──────────────┬──────────┐
│ # מסמך       │ שם הקובץ (לינק)    │ תיקיית משנה  │ סוג      │
├──────────────┼─────────────────────┼──────────────┼──────────┤
│ מסמך 1       │ 📎 חשבונית.pdf      │ פיננסי/2024  │ PDF      │
│ מסמך 2       │ 📎 חוזה-שכירות.docx │ משפטי/2024   │ DOCX     │
└──────────────┴─────────────────────┴──────────────┴──────────┘
```
- העמודה הראשונה **מימין** (RTL: `bidiVisual`).
- שם הקובץ = היפר-לינק כחול לחיץ.

#### חלק ג' — כותרת עליונה
- בראש המסמך: **"לפתיחת כל המסמכים בתיקייה אחת:"** + לינק לתיקיית ה-Drive הראשית.

#### הגדרות RTL ב-DOCX (`python-docx`):
```python
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# RTL לכל פסקה
pPr = paragraph._p.get_or_add_pPr()
bidi = OxmlElement('w:bidi')
bidi.set(qn('w:val'), '1')
pPr.append(bidi)

# RTL לטבלה
tblPr = table._tbl.tblPr
bidiVisual = OxmlElement('w:bidiVisual')
tblPr.append(bidiVisual)
```

### Phase 4B — יצירת קוד Python (כשכלים לא זמינים)

אם אין אפשרות ליצור DOCX ישירות:
1. ייצר סקריפט Python מלא עם `python-docx` שהמשתמש מוריד ומריץ.
2. כלול `requirements.txt`: `python-docx>=0.8.11`.
3. הסקריפט מקבל JSON עם המיפוי ומייצר DOCX מושלם.

### Phase 5 — אימות ויזואלי

1. **אמת לינקים** — ודא שכל URL מתחיל ב-`https://drive.google.com/` ולא בנתיב מקומי.
2. **בדוק RTL** — כיוון הטבלה (עמודה ראשונה מימין), כיוון פסקאות.
3. **בדוק צבע לינקים** — כחול + קו תחתון (סגנון היפר-לינק סטנדרטי).
4. **צור PDF** — המר DOCX → PDF (דרך `libreoffice --convert-to pdf` או כלי זמין).
5. **אמת PDF** — ודא שהלינקים לחיצים גם ב-PDF.

### Phase 6 — מסירה למשתמש

הצג:
```
✅ האינדקס המקושר מוכן!

📄 DOCX (לעריכה): [נתיב/קישור]
📕 PDF (לשליחה):   [נתיב/קישור]

📊 סיכום:
- 15 מסמכים מקושרים
- 2 אזכורים שדורשים בדיקה ידנית (סומנו בצהוב)
- ⚠️ תזכורת: שנה הרשאת תיקייה ל"צופה" לפני שליחה

📎 קישור לתיקייה הראשית: [URL]
```

---

## 📋 פורמט טבלת המפתח

```markdown
<div dir="rtl" lang="he">

# 📚 אינדקס מסמכים מקושר
_נוצר: 2026-06-25 | סה"כ מסמכים: 15_

## 🔗 קישור לתיקייה הראשית
[📁 פתח את כל המסמכים](https://drive.google.com/drive/folders/...)

## 📋 טבלת מפתח

| # | אירוע / אזכור | שם הקובץ | תיקיית משנה | סוג | תאריך מסמך |
|---|---------------|----------|-------------|-----|-----------|
| 1 | חשבונית חשמל אוקטובר | [📎 חשבונית-חשמל-10-2024.pdf](https://drive.google.com/...) | פיננסי | PDF | 2024-10-15 |
| 2 | חוזה שכירות | [📎 חוזה-שכירות-2024.pdf](https://drive.google.com/...) | משפטי | PDF | 2024-01-01 |

</div>
```

---

## 🌐 התאמה לסביבות Claude שונות

### Claude Code (CLI / Web App)
- **מלא:** סריקת Drive אוטומטית + יצירת DOCX/PDF ישירות.
- **כלים:** Google Drive MCP + `python-docx` + `libreoffice`.
- הסקיל פועל אוטומטית עם כל הפאזות.

### Claude.ai (Chat רגיל)
- **חלקי:** המשתמש מדביק קישורים ידנית (Phase 2B).
- **פלט:** קוד Python מוכן להרצה (Phase 4B) או Artifact עם HTML.
- הסקיל מנחה את המשתמש שלב-שלב.

### Claude Cowork
- **תלוי באינטגרציות:** אם Google Drive מחובר → Phase 2A, אחרת → Phase 2B.
- **פלט:** מסמך דרך כלי Cowork הזמינים.

### הנחיה אוניברסלית לכל הסביבות
בתחילת כל הפעלה, בדוק:
```
1. האם Google Drive MCP/Integration זמין? → קבע Phase 2A/2B
2. האם python-docx או pandoc זמינים?     → קבע Phase 4A/4B
3. האם LibreOffice זמין?                  → קבע אם PDF אפשרי
4. התאם את התהליך בהתאם
```

---

## ❌ מה הסקיל לעולם לא יעשה

- לא ישתמש בנתיבים מקומיים (`C:\`, `/Users/`) כקישורים — רק `https://drive.google.com/`.
- לא ישנה / ימחק / יזיז קבצים ב-Google Drive.
- לא ידלג על אימות הרשאות שיתוף.
- לא ייצר מסמך LTR כשהשפה היא עברית.
- לא ידלג על אישור המשתמש (Phase 3 → Phase 4).
- לא ישלח את המסמך במייל בלי אישור מפורש.

---

## 🚀 דוגמאות הפעלה

**עברית — Claude Code:**
> "בנה לי אינדקס מקושר למסמכי ההשתלשלות מתיקיית ה-Drive הזו: [URL]"

**עברית — Claude.ai:**
> "יש לי 12 מסמכים ב-Drive. תבנה לי מסמך Word עם טבלה שכל שורה היא לינק לחיץ לקובץ"

**English — Any environment:**
> "Create a linked index document from my Google Drive folder for my lawyer"

**מצומצם:**
> "תקשר את הנספחים במכתב לקבצים ב-Drive"

---

_Skill version: 1.0.0 | Repo: avi-t1 | Compatible: Claude Code, Claude.ai, Claude Cowork_
