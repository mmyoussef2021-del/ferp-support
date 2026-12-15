# -*- coding: utf-8 -*-
import json, shutil, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from i18n_content import C
from i18n_pages import FAQ, SUPPORT, TAWK, WA
REPO = Path(__file__).resolve().parents[1]
SRC = REPO / 'frontend' / 'ferp'
OUT = Path(os.environ.get('FERP_OUT') or (REPO / 'frontend' / 'ferp'))
ALL = json.load(open(SRC / 'videos_i18n.json', encoding='utf-8'))
THEME = '''(function(){var K="ferp-theme",r=document.documentElement;
function g(){try{return localStorage.getItem(K)}catch(e){return null}}
function s(v){try{localStorage.setItem(K,v)}catch(e){}}
function p(t){if(t==="dark")r.setAttribute("data-theme","dark");else r.removeAttribute("data-theme");
var b=document.querySelector(".theme-toggle");if(b){b.setAttribute("aria-pressed",t==="dark"?"true":"false");
var d=b.getAttribute("data-dark")||"Dark mode",l=b.getAttribute("data-light")||"Light mode";
b.setAttribute("title",t==="dark"?l:d);b.setAttribute("aria-label",t==="dark"?l:d);}}
if(g()==="dark")r.setAttribute("data-theme","dark");
function i(){var b=document.querySelector(".theme-toggle");if(!b)return;
p(r.getAttribute("data-theme")==="dark"?"dark":"light");
b.addEventListener("click",function(){var n=r.getAttribute("data-theme")==="dark"?"light":"dark";p(n);s(n);});}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",i);else i();})();'''
LANG_CSS = """
/* مبدّل اللغة في الهيدر */
.lang-sw{display:flex;gap:4px;align-items:center;margin-inline-end:6px}
.lang-sw a{font-size:11.5px;font-weight:700;padding:5px 9px;border-radius:8px;color:var(--muted);border:1px solid var(--line);line-height:1}
.lang-sw a:hover{color:var(--accent);border-color:var(--accent-line)}
.lang-sw a.on{background:var(--accent);border-color:var(--accent);color:#fff}
.nav{gap:14px}
.brand{flex-shrink:0}
.brand .sub{white-space:nowrap}
nav ul{white-space:nowrap;gap:16px}
.nav-cta{flex-shrink:0}
.nav-cta .btn{white-space:nowrap}
@media(max-width:1280px){.brand .sub{display:none}nav ul{gap:12px;font-size:12.5px}}
@media(max-width:1080px){nav ul{display:none}}
@media(max-width:900px){.lang-sw a{padding:4px 6px;font-size:10.5px}}
/* موبايل: الهيدر كان بيطلع أوسع من الشاشة (سويتشر + زرار المساعد) */
@media(max-width:520px){
  .lang-sw{gap:3px;margin-inline-end:2px}
  .lang-sw a{padding:3px 5px;font-size:9.5px;border-radius:6px}
  .nav-cta{gap:6px}
  .theme-toggle{width:32px;height:32px}
  .nav{gap:8px}
}
@media(max-width:430px){
  .nav-cta .btn-primary{display:none}   /* زر «اسأل المساعد» — المساعد العائم وزر الهيرو موجودين */
  .brand img{height:26px}
}
"""
for lang in ['ar','en','fr','tr']:
    d = OUT / lang / 'assets'
    (d / 'img').mkdir(parents=True, exist_ok=True)
    (d / 'thumbs').mkdir(parents=True, exist_ok=True)
    css = (Path(__file__).resolve().parent / 'assets' / 'style.css').read_text(encoding='utf-8') + LANG_CSS
    if lang != 'ar':
        css += (Path(__file__).resolve().parent / 'ltr.css').read_text(encoding='utf-8')
    (d / 'style.css').write_text(css, encoding='utf-8')
    shutil.copy(Path(__file__).resolve().parent / 'assets' / 'img' / 'ferp-logo.png', d / 'img' / 'ferp-logo.png')
    shutil.copy(Path(__file__).resolve().parent / 'assets' / 'img' / 'ultimate.png', d / 'img' / 'ultimate.png')
    (d / 'theme.js').write_text(THEME, encoding='utf-8')
    shutil.copy(Path(__file__).resolve().parent / 'site.js', d / 'site.js')
    ids = {v['id'] for v in ALL[lang]}
    for vid in ids:
        s = SRC / 'assets' / 'thumbs' / f'{vid}.jpg'
        if not s.exists(): s = Path('/downloads/work/thumbs2') / f'{vid}.jpg'
        if s.exists(): shutil.copy(s, d / 'thumbs' / f'{vid}.jpg')
    if lang == 'ar':
        (d / 'video').mkdir(exist_ok=True)
        shutil.copy(Path(__file__).resolve().parent / 'assets' / 'ferp-na2ati-loyalty.mp4', d / 'video' / 'ferp-na2ati-loyalty.mp4')

print('assets ok')
