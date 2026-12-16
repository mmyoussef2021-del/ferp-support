#!/usr/bin/env python3
"""Repair pass for the FERP static site (frontend/ferp/**).

1. The videos library links to /videos/s/costing/ in 603 places, but the section
   page directory was named "reports". Rename the directory so every link lands.
2. Video pages: add a static "open on Drive" fallback link under the player, so a
   visitor whose browser blocks the Drive frame still has a way in.
3. Copy the new site.js (loading state for the Drive cover) to all four languages
   and append the player CSS to both style.css variants.

Idempotent: safe to run more than once.
"""
import json
import os
import re
import shutil
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "ferp")
LANGS = ["ar", "en", "fr", "tr"]

FALLBACK = {
    "ar": "لو الفيديو مش بيفتح، افتحه على درايف ↗",
    "en": "Video not opening? Open it on Drive ↗",
    "fr": "La vidéo ne s'ouvre pas ? Ouvrez-la sur Drive ↗",
    "tr": "Video açılmıyor mu? Drive'da açın ↗",
}

CSS = """
/* ---------- player: Drive loading state + fallback link ---------- */
.player-loading{position:absolute;inset:0;display:grid;place-items:center;align-content:center;z-index:3;pointer-events:none;text-align:center;padding:16px;transition:opacity .4s ease}
.player-loading.hide{opacity:0}
.player-loading .pl-box{background:rgba(11,15,26,.74);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:14px 18px;display:grid;gap:9px;justify-items:center}
.player-loading .spin{width:32px;height:32px;border-radius:50%;border:3px solid rgba(255,255,255,.22);border-top-color:#f38121;animation:plspin .9s linear infinite}
.player-loading b{font-size:13.5px;font-weight:700;color:#f2f5fb;line-height:1.6}
.player-loading small{font-size:11.5px;color:#b9c2d4;line-height:1.6}
@keyframes plspin{to{transform:rotate(360deg)}}
.player-fallback{margin-top:10px;font-size:12.5px;line-height:1.9}
.player-fallback a{color:var(--accent);font-weight:700}
"""


def rename_section_dirs():
    moved = []
    for lang in LANGS:
        src = os.path.join(ROOT, lang, "videos", "s", "reports")
        dst = os.path.join(ROOT, lang, "videos", "s", "costing")
        if os.path.isdir(src) and not os.path.isdir(dst):
            shutil.move(src, dst)
            moved.append(lang)
        elif os.path.isdir(src) and os.path.isdir(dst):
            print("WARN both exist, leaving alone:", src)
    return moved


PLAYER_RE = re.compile(r'<div class="player">(.*?)</div>', re.S)


def add_fallback_link(lang, path, html):
    """Insert the Drive fallback link under the player on video pages."""
    if "player-fallback" in html:
        return html, False
    m = PLAYER_RE.search(html)
    if not m:
        return html, False
    inner = m.group(1)
    link = None
    dm = re.search(r'data-id="([A-Za-z0-9_-]+)"', inner)
    if dm:
        link = "https://drive.google.com/file/d/%s/view" % dm.group(1)
    else:
        sm = re.search(r'<source src="([^"]+)"', inner)
        if sm:
            link = sm.group(1)
    if not link:
        return html, False
    block = '<p class="player-fallback"><a href="%s" target="_blank" rel="noopener">%s</a></p>' % (
        link,
        FALLBACK[lang],
    )
    return html[: m.end()] + block + html[m.end():], True


def copy_assets():
    base_js = None
    for lang in LANGS:
        p = os.path.join(ROOT, lang, "assets", "site.js")
        if base_js is None:
            base_js = p
            continue
        shutil.copyfile(base_js, p)
    css_done = set()
    for lang in LANGS:
        p = os.path.join(ROOT, lang, "assets", "style.css")
        body = open(p, encoding="utf-8").read()
        if ".player-loading" in body:
            continue
        key = hash(body)
        if key in css_done:
            continue
        css_done.add(key)
        with open(p, "a", encoding="utf-8") as f:
            f.write(CSS)


def main():
    moved = rename_section_dirs()
    print("section dirs renamed:", moved or "none (already done)")
    added = 0
    for dirpath, _, files in os.walk(os.path.join(ROOT)):
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, ROOT)
            lang = rel.split(os.sep)[0]
            if lang not in LANGS:
                continue
            if "videos" not in rel.split(os.sep):
                continue
            html = open(p, encoding="utf-8").read()
            new, changed = add_fallback_link(lang, p, html)
            if changed:
                open(p, "w", encoding="utf-8").write(new)
                added += 1
    print("fallback links added to", added, "pages")
    copy_assets()
    print("site.js + style.css synced")


if __name__ == "__main__":
    main()
