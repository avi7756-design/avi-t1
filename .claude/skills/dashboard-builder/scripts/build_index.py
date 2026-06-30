#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_index.py - סורק תיקייה ובונה data.json (מערך DATA) לדשבורד החיפוש.
שימוש:
  python build_index.py "<תיקיית_מקור>" -o data.json
כל רשומה: name, rel, top, dir, date, ext, size, h, type[], party[], status[], dup, href
שדה href נשאר ריק - הוא מתמלא בשלב מיפוי ה-Drive (ראה SKILL.md).
"""
import os, sys, json, re, argparse, datetime

SKIP_EXT = {'.tmp', '.lock', '.ini', '.db'}
SKIP_NAMES = {'desktop.ini', 'thumbs.db'}

def human(sz):
    for u in ['B','KB','MB','GB']:
        if sz < 1024: return f"{sz:.1f} {u}".replace('.0 ',' ')
        sz /= 1024
    return f"{sz:.1f} TB"

def classify_type(name, ext):
    n = name
    t = []
    kw = [('תצהיר','תצהיר'),('החלט','החלטה'),('פרוטוקול','פרוטוקול'),('פסק','פסק-דין'),
          ('תביע','כתב-תביעה'),('נספח','נספח'),('מכתב','מכתב'),('יפוי','יפוי-כוח'),
          ('יתר','דף-בנק'),('בנק','דף-בנק'),('חשבונ','דף-בנק'),('מענה','מענה'),
          ('מזכר','מזכר'),('סיכום','סיכום'),('אינדקס','אינדקס'),('תמלול','תמלול'),
          ('אינפוגרפ','אינפוגרפיקה'),('טבל','טבלה')]
    for k,v in kw:
        if k in n and v not in t: t.append(v)
    if ext in ('.jpg','.jpeg','.png','.gif','.webp','.heic') and 'תמונה' not in t: t.append('תמונה')
    if ext in ('.mp3','.wav','.m4a','.aac','.mp4','.mov') and 'מדיה' not in t: t.append('מדיה')
    if ext in ('.py','.js','.ps1','.bat','.sh') and 'סקריפט' not in t: t.append('סקריפט')
    if ext in ('.xlsx','.xls','.csv') and 'טבלה' not in t: t.append('טבלה')
    if not t: t.append({'pdf':'מסמך','docx':'מסמך','doc':'מסמך','txt':'טקסט','html':'אינדקס'}.get(ext.lstrip('.'),'קובץ'))
    return t

def classify_status(name, top, rel):
    n = name.lower()
    if 'ארכיון' in top or '08_' in top or 'old' in n or 'גיבוי' in n or 'backup' in n: return ['ארכיון']
    if 'נוטריון' in name or 'חתום' in name or 'signed' in n: return ['חתום']
    if 'טיוטה' in name or 'draft' in n or re.search(r'_v[01]\b', n): return ['טיוטה']
    if 'מוחלף' in name or 'ישן' in name: return ['מוחלף']
    if 'סופי' in name or 'מעודכן' in name or 'final' in n: return ['נוכחי']
    return ['פעיל']

def find_party(name):
    # Generic skill: no hardcoded names. To enable party-detection for a
    # specific project, set PARTY_NAMES to the relevant names.
    PARTY_NAMES = []
    return [p for p in PARTY_NAMES if p in name]

DATE_RE = re.compile(r'(\d{1,2})[._-](\d{1,2})[._-](\d{2,4})')
def find_date(name, mtime):
    m = DATE_RE.search(name)
    if m:
        d, mo, y = m.groups()
        if len(y) == 2: y = '20' + y
        try:
            return f"{int(y):04d}-{int(mo):02d}-{int(d):02d}"
        except ValueError:
            pass
    return datetime.date.fromtimestamp(mtime).isoformat()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('-o', '--out', default='data.json')
    a = ap.parse_args()
    src = os.path.abspath(a.src)
    rows = []
    namecount = {}
    for root, dirs, files in os.walk(src):
        for f in files:
            if f in SKIP_NAMES: continue
            ext = os.path.splitext(f)[1].lower()
            if ext in SKIP_EXT or f.startswith('~') or f.startswith('.~'): continue
            full = os.path.join(root, f)
            try: st = os.stat(full)
            except OSError: continue
            rel = os.path.relpath(full, src).replace('\\', '/')
            d = os.path.dirname(rel)
            top = rel.split('/')[0] if '/' in rel else ''
            namecount[f] = namecount.get(f, 0) + 1
            rows.append({
                'name': f, 'rel': rel, 'top': top, 'dir': d,
                'date': find_date(f, st.st_mtime), 'ext': ext.lstrip('.'),
                'size': st.st_size, 'h': human(st.st_size),
                'type': classify_type(f, ext), 'party': find_party(f),
                'status': classify_status(f, top, rel), 'dup': False, 'href': ''
            })
    for r in rows:
        r['dup'] = namecount.get(r['name'], 0) > 1
    rows.sort(key=lambda r: (r['top'], r['rel']))
    with open(a.out, 'w', encoding='utf-8') as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=0)
    print(f"{len(rows)} files indexed -> {a.out}")

if __name__ == '__main__':
    main()
