"""
Template code for creating an RTL Hebrew DOCX with clickable Drive hyperlinks.
Used by the drive-linked-index skill when python-docx is available.

Usage:
  python docx-rtl-template.py --mapping mapping.json --text input.txt --output output.docx
"""

import json
import argparse
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor, Cm
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("ERROR: python-docx is required. Install with: pip install python-docx>=0.8.11")
    sys.exit(1)


def set_rtl_paragraph(paragraph):
    """Set a paragraph to RTL direction."""
    pPr = paragraph._p.get_or_add_pPr()
    bidi = OxmlElement('w:bidi')
    bidi.set(qn('w:val'), '1')
    pPr.append(bidi)
    paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT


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


def add_hyperlink(paragraph, url, text, color="0000FF", underline=True):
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

    # RTL for Hebrew text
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


def build_linked_index(text_content, mapping, folder_url, output_path):
    """
    Build the full linked index document.

    Args:
        text_content: The narrative text (e.g., "השתלשלות אירועים")
        mapping: List of dicts with keys: reference, filename, drive_url, subfolder, doc_type, date
        folder_url: URL to the main Drive folder
        output_path: Path for the output DOCX file
    """
    doc = Document()

    # Set RTL for the entire document
    for section in doc.sections:
        set_rtl_section(section)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    # --- Part 3 (top): Master folder link ---
    p_header = doc.add_paragraph()
    set_rtl_paragraph(p_header)
    run = p_header.add_run("לפתיחת כל המסמכים בתיקייה אחת: ")
    run.font.size = Pt(12)
    run.font.bold = True
    add_hyperlink(p_header, folder_url, "📁 פתח תיקייה ראשית")

    doc.add_paragraph("─" * 50)

    # --- Part 1: Narrative text with embedded links ---
    h1 = doc.add_heading("השתלשלות אירועים", level=1)
    set_rtl_paragraph(h1)

    processed_text = text_content
    for item in mapping:
        ref = item.get("reference", "")
        url = item.get("drive_url", "")
        if ref and url and ref in processed_text:
            parts = processed_text.split(ref, 1)
            if parts[0]:
                p = doc.add_paragraph()
                set_rtl_paragraph(p)
                run = p.add_run(parts[0])
                run.font.size = Pt(11)
                add_hyperlink(p, url, ref)
            processed_text = parts[1] if len(parts) > 1 else ""

    if processed_text.strip():
        p = doc.add_paragraph()
        set_rtl_paragraph(p)
        run = p.add_run(processed_text)
        run.font.size = Pt(11)

    doc.add_paragraph("─" * 50)

    # --- Part 2: Reference table ---
    h2 = doc.add_heading("טבלת מפתח מסמכים", level=1)
    set_rtl_paragraph(h2)

    headers = ["#", "אירוע / אזכור", "שם הקובץ", "תיקיית משנה", "סוג", "תאריך"]
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    set_rtl_table(table)

    # Header row
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        for p in hdr_cells[i].paragraphs:
            set_rtl_paragraph(p)
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(10)

    # Data rows
    for idx, item in enumerate(mapping, 1):
        row_cells = table.add_row().cells
        row_cells[0].text = str(idx)
        row_cells[1].text = item.get("reference", "")
        # Filename cell with hyperlink
        p_link = row_cells[2].paragraphs[0]
        set_rtl_paragraph(p_link)
        add_hyperlink(p_link, item.get("drive_url", "#"), f"📎 {item.get('filename', '')}")
        row_cells[3].text = item.get("subfolder", "")
        row_cells[4].text = item.get("doc_type", "")
        row_cells[5].text = item.get("date", "")

        for cell in row_cells:
            for p in cell.paragraphs:
                set_rtl_paragraph(p)
                for run in p.runs:
                    run.font.size = Pt(10)

    doc.save(str(output_path))
    print(f"✅ DOCX saved: {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Build RTL Hebrew DOCX with Drive hyperlinks")
    parser.add_argument("--mapping", required=True, help="JSON file with document mapping")
    parser.add_argument("--text", required=True, help="Text file with narrative content")
    parser.add_argument("--folder-url", required=True, help="Google Drive folder URL")
    parser.add_argument("--output", default="אינדקס-מקושר.docx", help="Output DOCX filename")
    args = parser.parse_args()

    with open(args.mapping, 'r', encoding='utf-8') as f:
        mapping = json.load(f)

    with open(args.text, 'r', encoding='utf-8') as f:
        text_content = f.read()

    build_linked_index(text_content, mapping, args.folder_url, args.output)


if __name__ == "__main__":
    main()
