"""Build functions/_kb.json and functions/_videos.json from the built site.

Run after the site is built into dist/ferp (see README):
    python3 pages/build_kb.py dist/ferp pages/functions
"""
import glob, html, json, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "dist/ferp"
OUT = sys.argv[2] if len(sys.argv) > 2 else "pages/functions"


def strip_html(s):
    s = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', s)
    s = re.sub(r'(?s)<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def chunks(text, size=700):
    out, cur = [], ''
    for w in text.split(' '):
        if len(cur) + len(w) + 1 > size:
            if cur:
                out.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        out.append(cur)
    return out


kb = []
for p in sorted(glob.glob(os.path.join(ROOT, 'ar', '**', 'index.html'), recursive=True)):
    rel = os.path.relpath(p, os.path.join(ROOT, 'ar'))
    if re.match(r'videos/video-\d+/index\.html$', rel):
        continue
    raw = open(p, encoding='utf-8').read()
    m = re.search(r'(?is)<title>(.*?)</title>', raw)
    title = re.sub(r'\s+', ' ', html.unescape(m.group(1))).strip() if m else rel
    txt = re.sub(re.escape(title), ' ', strip_html(raw), count=1)
    url = '/ferp/ar/' + rel.replace('index.html', '')
    for c in chunks(txt):
        if len(c) > 120:
            kb.append({"u": url, "t": title, "x": c})

videos = {}
for lang in ('ar', 'en', 'fr', 'tr'):
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, lang, 'videos', 'video-*', 'index.html')),
                    key=lambda s: int(re.search(r'video-(\d+)', s).group(1))):
        n = int(re.search(r'video-(\d+)', p).group(1))
        raw = open(p, encoding='utf-8').read()
        h1 = re.search(r'(?is)<h1[^>]*>(.*?)</h1>', raw)
        rows.append({"n": n, "t": (strip_html(h1.group(1))[:120] if h1 else ''),
                     "u": f"/ferp/{lang}/videos/video-{n}/"})
    videos[lang] = rows

os.makedirs(OUT, exist_ok=True)
json.dump(kb, open(os.path.join(OUT, '_kb.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(videos, open(os.path.join(OUT, '_videos.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('chunks:', len(kb), 'videos:', {k: len(v) for k, v in videos.items()})
