#!/usr/bin/env python3
"""Turns the legal Word documents into the JSON the /terms and /privacy pages render.

    python3 scripts/legal-from-docx.py            # reads ../terms/*.docx, writes src/legal/*.json

Structure, as the documents are written:
  - first paragraph            → page title
  - first numbered list (1.)   → section headings, numbered 1, 2, 3…
  - other list paragraphs      → clauses of the current section, numbered 1.1, 1.2… (the text cross-
                                 references them: "clause 3.3", "section 4")
  - lower-roman lists (i.)     → sub-items of the clause before them
Bold runs are kept as <strong>; everything else is escaped text. Standard library only.
"""
import html
import json
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = {
    'terms': ROOT.parent / 'terms' / 'Creamob Terms and Conditions.docx',
    'privacy': ROOT.parent / 'terms' / 'Creamob Privacy Policy.docx',
}
OUT = ROOT / 'src' / 'legal'


def list_formats(docx):
    """numId → level-0 number format (decimal, bullet, lowerRoman…)."""
    names = docx.namelist()
    if 'word/numbering.xml' not in names:
        return {}
    xml = docx.read('word/numbering.xml').decode('utf-8')
    abstract = {}
    for aid, body in re.findall(r'<w:abstractNum [^>]*w:abstractNumId="(\d+)"[^>]*>(.*?)</w:abstractNum>', xml, re.S):
        lvl0 = re.search(r'<w:lvl w:ilvl="0".*?</w:lvl>', body, re.S)
        fmt = re.search(r'<w:numFmt w:val="([^"]+)"', lvl0.group(0)) if lvl0 else None
        abstract[aid] = fmt.group(1) if fmt else 'decimal'
    return {nid: abstract.get(aid, 'decimal')
            for nid, aid in re.findall(r'<w:num w:numId="(\d+)"[^>]*>\s*<w:abstractNumId w:val="(\d+)"', xml)}


def paragraph_html(p):
    """The paragraph's text with bold runs as <strong>, adjacent runs merged."""
    parts = []  # [bold, text]
    for run in re.findall(r'<w:r[ >].*?</w:r>', p, re.S):
        text = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', run))
        if not text:
            continue
        text = html.unescape(text)
        rpr = re.search(r'<w:rPr>(.*?)</w:rPr>', run, re.S)
        bold = bool(rpr and re.search(r'<w:b(?: w:val="(?:1|true)")?/>', rpr.group(1)))
        if parts and parts[-1][0] == bold:
            parts[-1][1] += text
        else:
            parts.append([bold, text])
    out = ''.join(f'<strong>{html.escape(t)}</strong>' if b and t.strip() else html.escape(t) for b, t in parts)
    # Links to our own site become clickable (relative, so they work on any host serving the site).
    out = re.sub(r'https://creamobpicx\.com(/[\w-]+)?', lambda m: f'<a href="{m.group(1) or "/"}">{m.group(0)}</a>', out)
    # Contact email addresses and +country phone numbers become mailto:/tel: links.
    out = re.sub(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+', lambda m: f'<a href="mailto:{m.group(0)}">{m.group(0)}</a>', out)
    out = re.sub(r'\+\d[\d ]{7,16}\d', lambda m: f'<a href="tel:{m.group(0).replace(" ", "")}">{m.group(0)}</a>', out)
    return re.sub(r'\s+', ' ', out).strip().replace('<strong> ', ' <strong>').replace(' </strong>', '</strong> ')


def convert(path):
    docx = zipfile.ZipFile(path)
    formats = list_formats(docx)
    body = docx.read('word/document.xml').decode('utf-8')
    doc = {'title': '', 'sections': []}
    heading_list = None
    for p in re.findall(r'<w:p[ >].*?</w:p>', body, re.S):
        content = paragraph_html(p)
        if not content:
            continue
        num = re.search(r'<w:numId w:val="(\d+)"', p)
        if not num:
            if not doc['title']:
                doc['title'] = html.unescape(re.sub('<[^>]+>', '', content))
            elif doc['sections'] and doc['sections'][-1]['clauses']:
                doc['sections'][-1]['clauses'][-1]['html'] += ' ' + content
            continue
        nid = num.group(1)
        heading_list = heading_list or nid
        if nid == heading_list:
            doc['sections'].append({'title': html.unescape(re.sub('<[^>]+>', '', content)), 'clauses': []})
        elif formats.get(nid) == 'lowerRoman' and doc['sections'] and doc['sections'][-1]['clauses']:
            doc['sections'][-1]['clauses'][-1]['items'].append(content)
        elif doc['sections']:
            doc['sections'][-1]['clauses'].append({'html': content, 'items': []})
    return doc


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, src in SOURCES.items():
        if not src.exists():
            sys.exit(f'Missing {src}')
        doc = convert(src)
        (OUT / f'{key}.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        clauses = sum(len(s['clauses']) for s in doc['sections'])
        print(f'{key}: "{doc["title"]}" — {len(doc["sections"])} sections, {clauses} clauses → src/legal/{key}.json')


if __name__ == '__main__':
    main()
