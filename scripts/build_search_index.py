# -*- coding: utf-8 -*-
"""يبني فهرس البحث (فيديوهات + أسئلة شائعة) لكل لغة من الصفحات المبنية نفسها.

المخرَج: frontend/ferp/<lang>/assets/search.js  فيه window.FERP_SEARCH = [...]
كل عنصر: {t: العنوان, d: وصف قصير, u: اللينك, k: video|faq}
"""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = Path(__import__('os').environ.get('FERP_OUT') or (REPO / 'frontend' / 'ferp'))
PREFIX = (__import__('os').environ.get('FERP_PREFIX', '/ferp') or '').rstrip('/')
LANGS = ['ar', 'en', 'fr', 'tr']

TAG = re.compile(r'<[^>]+>')


def text(html):
    html = re.sub(r'<script.*?</script>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<style.*?</style>', ' ', html, flags=re.S | re.I)
    t = TAG.sub(' ', html)
    t = (t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&quot;', '"')
          .replace('&#x27;', "'").replace('&lt;', '<').replace('&gt;', '>'))
    return re.sub(r'\s+', ' ', t).strip()


def first_p_after(html, pos):
    m = re.search(r'<p[^>]*>(.*?)</p>', html[pos:], re.S)
    return text(m.group(1)) if m else ''


def build(lang):
    base = ROOT / lang
    out = []
    vids = sorted((base / 'videos').glob('video-*/index.html'),
                  key=lambda p: int(re.search(r'video-(\d+)', str(p)).group(1)))
    for f in vids:
        html = f.read_text(encoding='utf-8')
        m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
        if not m:
            continue
        title = text(m.group(1))
        desc = first_p_after(html, m.end())[:220]
        num = re.search(r'video-(\d+)', str(f)).group(1)
        out.append({'t': title, 'd': desc, 'u': f'{PREFIX}/{lang}/videos/video-{num}/', 'k': 'video'})

    faq = base / 'support' / 'faq' / 'index.html'
    nfaq = 0
    if faq.exists():
        html = faq.read_text(encoding='utf-8')
        for m in re.finditer(r'<details[^>]*class="[^"]*faqq[^"]*"[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>', html, re.S):
            q = text(m.group(1))
            a = text(m.group(2))[:260]
            if q:
                out.append({'t': q, 'd': a, 'u': f'{PREFIX}/{lang}/support/faq/', 'k': 'faq'})
                nfaq += 1

    (base / 'assets').mkdir(parents=True, exist_ok=True)
    js = 'window.FERP_SEARCH=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'
    (base / 'assets' / 'search.js').write_text(js, encoding='utf-8')
    print(lang, 'videos', len(vids), 'faq', nfaq, 'bytes', len(js))


if __name__ == '__main__':
    for l in LANGS:
        build(l)
