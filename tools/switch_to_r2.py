#!/usr/bin/env python3
"""Swap the Drive iframe player for a native <video> served from the bucket.

For every video page that still carries a Drive cover button, replace

    <div class="player"><button class="cover" data-id=...>...</button></div>
    <p class="player-fallback">...</p>

with a plain <video> whose source is <base>/<lang>/v<page:03d>.mp4, keeping the
existing local thumbnail as the poster. One tap to play, no third-party frame,
no Google cookies, works in in-app browsers.

    python3 tools/switch_to_r2.py --base https://video.ultimate-erp.net
    python3 tools/switch_to_r2.py --base /media --root /tmp/copy --dry-run

Idempotent: pages already switched (marked data-player="r2") are skipped.
"""
import argparse
import os
import re

FALLBACK = {
    "ar": "الفيديو مش بيفتح؟ افتحه في تاب جديد ↗",
    "en": "Video not playing? Open it in a new tab ↗",
    "fr": "La vidéo ne se lit pas ? Ouvrez-la dans un nouvel onglet ↗",
    "tr": "Video oynamıyor mu? Yeni sekmede açın ↗",
}

PLAYER = re.compile(r'<div class="player"><button class="cover" data-id="([A-Za-z0-9_-]+)"[^>]*>.*?</button></div>(?:<p class="player-fallback">.*?</p>)?', re.S)


def page_no(path):
    m = re.search(r"video-(\d+)$", os.path.basename(os.path.dirname(path)))
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="public base URL of the bucket, e.g. https://video.ultimate-erp.net")
    ap.add_argument("--root", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "ferp"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    base = args.base.rstrip("/")

    changed = skipped = 0
    for dirpath, _, files in os.walk(args.root):
        if "index.html" not in files:
            continue
        p = os.path.join(dirpath, "index.html")
        rel = os.path.relpath(p, args.root)
        lang = rel.split(os.sep)[0]
        if lang not in FALLBACK:
            continue
        n = page_no(p)
        if not n:
            continue
        html = open(p, encoding="utf-8").read()
        if 'data-player="r2"' in html:
            skipped += 1
            continue
        m = PLAYER.search(html)
        if not m:
            continue
        fid = m.group(1)
        src = "%s/%s/v%03d.mp4" % (base, lang, n)
        poster = "/ferp/%s/assets/thumbs/%s.jpg" % (lang, fid)
        block = (
            '<div class="player" data-player="r2"><video controls controlslist="nodownload" disablepictureinpicture oncontextmenu="return false" preload="metadata" playsinline '
            'poster="%s" style="position:absolute;inset:0;width:100%%;height:100%%;object-fit:contain;background:#0b0f1a">'
            '<source src="%s" type="video/mp4"></video></div>'
            '<p class="player-fallback"><a href="%s" target="_blank" rel="noopener">%s</a></p>'
        ) % (poster, src, src, FALLBACK[lang])
        html = html[: m.start()] + block + html[m.end():]
        changed += 1
        if not args.dry_run:
            open(p, "w", encoding="utf-8").write(html)
    print(("would switch" if args.dry_run else "switched"), changed, "pages; already switched:", skipped)


if __name__ == "__main__":
    main()
