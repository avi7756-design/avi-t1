"""
Build a professionally formatted DOCX with clickable Google Drive hyperlinks.
Supports both RTL (Hebrew/Arabic) and LTR (English/etc.) documents.

Used by the drive-linked-index skill. Can also be run standalone:

  python docx-rtl-template.py --mapping mapping.json --text input.txt \
      --folder-url "https://drive.google.com/drive/folders/..." \
      --output output.docx --direction rtl --title "אינדקס מסמכים"
"""

import json
import argparse
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("ERROR: python-docx is required. Install with: pip install python-docx>=0.8.11")
    sys.exit(1)

DRIVE_URL_PATTERN = re.compile(
    r'^https://drive\.google\.com/(file/d/|drive/folders/|open\?id=)'
)

LABELS = {
    "rtl": {
        "folder_link": "לפתיחת כל המסמכים בתיקייה אחת: ",
        "open_folder": "פתח תיקייה ראשית",
        "default_title": "השתלשלות אירועים",
        "table_title": "טבלת מפתח מסמכים",
        "headers": ["#", "אירוע / אזכור", "שם הקובץ", "תיקיית משנה", "סוג", "תאריך"],
    },
    "ltr": {
        "folder_link": "Open all documents in one folder: ",
        "open_folder": "Open main folder",
        "default_title": "Document Timeline",
        "table_title": "Document Reference Table",
        "headers": ["#", "Reference", "Filename", "Subfolder", "Type", "Date"],
    },
}


def validate_drive_url(url):
    """Return True if url is a valid Google Drive link."""
    return bool(DRIVE_URL_PATTERN.match(url))


def validate_mapping(mapping):
    """Validate all entries have Drive URLs. Returns (valid, errors)."""
    errors = []
    for i, item in enumerate(mapping):
        url = item.get("drive_url", "")
        if not url:
            errors.append(f"Entry {i+1} ({item.get('reference', '?')}): missing drive_url")
        elif not validate_drive_url(url):
            errors.append(f"Entry {i+1} ({item.get('reference', '?')}): invalid URL '{url}' — must start with https://drive.google.com/")
    return len(errors) == 0, errors


def set_rtl_paragraph(paragraph):
    """Set a paragraph to RTL direction."""
    pPr = paragraph._p.get_or_add_pPr()
    bidi = OxmlElement('w:bidi')
    bidi.set(qn('w:val'), '1')
    pPr.append(bidi)
    paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT


def set_ltr_paragraph(paragraph):
    """Set a paragraph to LTR direction (explicit)."""
    paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT


def set_paragraph_direction(paragraph, direction):
    if direction == "rtl":
        set_rtl_paragraph(paragraph)
    else:
        set_ltr_paragraph(paragraph)


def set_rtl_table(table):
    """Set a table to RTL visual layout (first column on the right)."""
    tblPr = table._tbl.tblPr
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        table._tbl.insert(0, tblPr)
    bidiVisual = OxmlElement('w:bidiVisual')
    tblPr.append(bidiVisual)


def set_rtl_section(section):
    """Set the entire section to RTL."""
    sectPr = section._sectPr
    bidi = OxmlElement('w:bidi')
    bidi.set(qn('w:val'), '1')
    sectPr.append(bidi)


def add_hyperlink(paragraph, url, text, color="0000FF", underline=True, direction="rtl"):
    """Add a clickable hyperlink to a paragraph."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True
    )

    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)

    new_run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')

    c = OxmlElement('w:color')
    c.set(qn('w:val'), color)
    rPr.append(c)

    if underline:
        u = OxmlElement('w:u')
        u.set(qn('w:val'), 'single')
        rPr.append(u)

    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '22')
    rPr.append(sz)

    if direction == "rtl":
        rtl = OxmlElement('w:rtl')
        rPr.append(rtl)

    rStyle = OxmlElement('w:rStyle')
    rStyle.set(qn('w:val'), 'Hyperlink')
    rPr.append(rStyle)

    new_run.append(rPr)
    t = OxmlElement('w:t')
    t.set(qn('xml:space'), 'preserve')
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)

    return hyperlink


def build_linked_index(text_content, mapping, folder_url, output_path,
                       direction="rtl", title=None):
    """
    Build the full linked index document.

    Args:
        text_content: The narrative text (e.g., timeline of events)
        mapping: List of dicts with keys: reference, filename, drive_url, subfolder, doc_type, date
        folder_url: URL to the main Drive folder
        output_path: Path for the output DOCX file
        direction: "rtl" for Hebrew/Arabic, "ltr" for English/other
        title: Custom document title (defaults based on direction)
    """
    if not validate_drive_url(folder_url):
        print(f"WARNING: folder URL does not look like a Drive link: {folder_url}", file=sys.stderr)

    ok, errors = validate_mapping(mapping)
    if not ok:
        print("WARNING: mapping validation issues:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)

    labels = LABELS.get(direction, LABELS["ltr"])
    if title is None:
        title = labels["default_title"]

    doc = Document()

    for section in doc.sections:
        if direction == "rtl":
            set_rtl_section(section)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    # --- Master folder link (top) ---
    p_header = doc.add_paragraph()
    set_paragraph_direction(p_header, direction)
    run = p_header.add_run(labels["folder_link"])
    run.font.size = Pt(12)
    run.font.bold = True
    add_hyperlink(p_header, folder_url, labels["open_folder"], direction=direction)

    doc.add_paragraph("─" * 50)

    # --- Narrative text with embedded links ---
    h1 = doc.add_heading(title, level=1)
    set_paragraph_direction(h1, direction)

    processed_text = text_content
    for item in mapping:
        ref = item.get("reference", "")
        url = item.get("drive_url", "")
        if ref and url and ref in processed_text:
            parts = processed_text.split(ref, 1)
            if parts[0]:
                p = doc.add_paragraph()
                set_paragraph_direction(p, direction)
                run = p.add_run(parts[0])
                run.font.size = Pt(11)
                add_hyperlink(p, url, ref, direction=direction)
            processed_text = parts[1] if len(parts) > 1 else ""

    if processed_text.strip():
        p = doc.add_paragraph()
        set_paragraph_direction(p, direction)
        run = p.add_run(processed_text)
        run.font.size = Pt(11)

    doc.add_paragraph("─" * 50)

    # --- Reference table ---
    h2 = doc.add_heading(labels["table_title"], level=1)
    set_paragraph_direction(h2, direction)

    headers = labels["headers"]
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    if direction == "rtl":
        set_rtl_table(table)

    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        for p in hdr_cells[i].paragraphs:
            set_paragraph_direction(p, direction)
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(10)

    for idx, item in enumerate(mapping, 1):
        row_cells = table.add_row().cells
        row_cells[0].text = str(idx)
        row_cells[1].text = item.get("reference", "")
        p_link = row_cells[2].paragraphs[0]
        set_paragraph_direction(p_link, direction)
        add_hyperlink(p_link, item.get("drive_url", "#"),
                      item.get('filename', ''), direction=direction)
        row_cells[3].text = item.get("subfolder", "")
        row_cells[4].text = item.get("doc_type", "")
        row_cells[5].text = item.get("date", "")

        for cell in row_cells:
            for p in cell.paragraphs:
                set_paragraph_direction(p, direction)
                for run in p.runs:
                    run.font.size = Pt(10)

    doc.save(str(output_path))
    print(f"DOCX saved: {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Build a DOCX with clickable Google Drive hyperlinks (RTL/LTR)")
    parser.add_argument("--mapping", required=True,
                        help="JSON file with document mapping")
    parser.add_argument("--text", required=True,
                        help="Text file with narrative content")
    parser.add_argument("--folder-url", required=True,
                        help="Google Drive folder URL")
    parser.add_argument("--output", default="linked-index.docx",
                        help="Output DOCX filename")
    parser.add_argument("--direction", choices=["rtl", "ltr"], default="rtl",
                        help="Document direction: rtl (Hebrew/Arabic) or ltr (English)")
    parser.add_argument("--title",
                        help="Custom document title (overrides language default)")
    args = parser.parse_args()

    with open(args.mapping, 'r', encoding='utf-8') as f:
        mapping = json.load(f)

    with open(args.text, 'r', encoding='utf-8') as f:
        text_content = f.read()

    build_linked_index(text_content, mapping, args.folder_url, args.output,
                       direction=args.direction, title=args.title)


if __name__ == "__main__":
    main()
