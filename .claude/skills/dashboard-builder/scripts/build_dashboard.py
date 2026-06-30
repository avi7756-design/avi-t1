#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_dashboard.py - מזריק את data.json לתוך template.html ומפיק דשבורד HTML מוכן.
שימוש:
  python build_dashboard.py --data data.json --out my-dashboard.html \
      --title "מרכז שליטה - הפרויקט שלי" \
      --folder "https://drive.google.com/drive/folders/XXXX"
התבנית (template.html) נמצאת בתיקיית assets של הסקיל.
"""
import os, sys, json, argparse, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TEMPLATE = os.path.join(HERE, '..', 'assets', 'template.html')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--template', default=DEFAULT_TEMPLATE)
    ap.add_argument('--title', default='מרכז שליטה - דשבורד חיפוש')
    ap.add_argument('--subtitle', default=None)
    ap.add_argument('--folder', default='', help='קישור לתיקיית Google Drive המשותפת')
    a = ap.parse_args()

    data = json.load(open(a.data, encoding='utf-8'))
    tpl = open(a.template, encoding='utf-8').read()

    today = datetime.date.today().strftime('%d.%m.%Y')
    subtitle = a.subtitle or f"דשבורד חיפוש · {len(data)} קבצים · עודכן {today}"

    html = (tpl
        .replace('__DATA__', json.dumps(data, ensure_ascii=False))
        .replace('__TITLE__', a.title)
        .replace('__SUBTITLE__', subtitle)
        .replace('__FOLDER__', a.folder))

    open(a.out, 'w', encoding='utf-8', newline='').write(html)
    print(f"dashboard written -> {a.out}  ({len(data)} files)")

if __name__ == '__main__':
    main()
