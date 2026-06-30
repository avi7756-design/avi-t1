#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
match_drive.py - ממלא את שדה href בכל רשומה ב-data.json לפי קובץ אינדקס של Google Drive.
קלט:
  data.json        - פלט build_index.py (רשומות עם name/rel/dir, href ריק)
  drive_index.json - מערך קבצים מ-Drive: [{ "title","viewUrl","path","mimeType" }, ...]
                     (מיוצר ע"י Claude מסריקת ה-Drive דרך MCP search_files - ראה SKILL.md)
שימוש:
  python match_drive.py --data data.json --drive drive_index.json
מדפיס דוח כיסוי. רשומות שלא נמצא להן קובץ נשארות עם href ריק (יוצגו כ"תיקייה").
"""
import json, argparse, os, re, collections

def norm(s):
    return re.sub(r'[\s_]+', ' ', (s or '')).strip()

def stripext(name):
    return re.sub(r'\.[A-Za-z0-9]{1,5}$', '', name)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--drive', required=True)
    a = ap.parse_args()
    data = json.load(open(a.data, encoding='utf-8'))
    drive = json.load(open(a.drive, encoding='utf-8'))

    # indices
    by_title = collections.defaultdict(list)   # exact title
    by_titlenoext = collections.defaultdict(list)
    for d in drive:
        t = norm(d.get('title'))
        by_title[t].append(d)
        by_titlenoext[norm(stripext(d.get('title','')))].append(d)

    def best(cands, rel):
        if len(cands) == 1: return cands[0]
        relfolders = set(norm(x) for x in (rel or '').split('/')[:-1])
        scored = sorted(cands, key=lambda d: -len(relfolders & set(norm(x) for x in (d.get('path','')).split('/'))))
        return scored[0]

    stats = collections.Counter()
    for r in data:
        name = r['name']; rel = r['rel']
        n = norm(name); nne = norm(stripext(name))
        hit = None; kind = 'none'
        # 1) full path exact
        for d in drive:
            if norm(d.get('path','')).endswith(n):
                hit = d; kind = 'path'; break
        # 2) exact title
        if not hit and by_title.get(n):
            hit = best(by_title[n], rel); kind = 'title'
        # 3) converted google-doc (lost extension)
        if not hit and by_titlenoext.get(nne):
            hit = best(by_titlenoext[nne], rel); kind = 'converted'
        if hit:
            r['href'] = hit.get('viewUrl', '')
            stats[kind] += 1
        else:
            stats['none'] += 1

    json.dump(data, open(a.data, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    total = len(data); matched = total - stats['none']
    print(f"matched {matched}/{total} ({100*matched//total if total else 0}%)")
    for k in ('path','title','converted','none'):
        print(f"  {k}: {stats[k]}")

if __name__ == '__main__':
    main()
