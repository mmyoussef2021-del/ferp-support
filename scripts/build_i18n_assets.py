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
  .nav-ask{display:none}   /* زر «اسأل المساعد» — المساعد العائم وزر الهيرو موجودين */
  .brand img{height:26px}
}
/* ---------- بحث + ديمو ---------- */
.search-open{width:36px;height:36px;flex:0 0 auto;display:grid;place-items:center;border-radius:9px;border:1px solid var(--line);background:var(--bg);color:var(--ink2);cursor:pointer;padding:0}
.search-open svg{width:16px;height:16px}
.search-open:hover{border-color:var(--accent-line);color:var(--accent)}
.sbox{position:fixed;inset:0;background:rgba(12,14,22,.55);z-index:80;display:flex;align-items:flex-start;justify-content:center;padding:8vh 16px 16px}
.sbox[hidden]{display:none}
.sbox-in{width:100%;max-width:640px;background:var(--bg);border:1px solid var(--line);border-radius:14px;box-shadow:0 24px 60px -20px rgba(0,0,0,.5);overflow:hidden}
.sbox-bar{display:flex;align-items:center;gap:8px;padding:12px;border-bottom:1px solid var(--line)}
.sbox-bar input{flex:1;border:0;background:transparent;font:inherit;font-size:15px;color:var(--ink);outline:none}
.sbox-x{width:32px;height:32px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--muted);font-size:18px;line-height:1;cursor:pointer}
.sbox-out{max-height:60vh;overflow:auto;padding:6px}
.sres{display:block;padding:10px 12px;border-radius:9px;text-decoration:none;color:inherit}
.sres:hover,.sres:focus{background:var(--soft)}
.sres b{display:block;font-size:14px;font-weight:800;margin-bottom:3px}
.sres span{font-size:12px;color:var(--muted);display:block;line-height:1.6}
.sres i{font-style:normal;font-size:10.5px;font-weight:800;color:var(--accent);border:1px solid var(--accent-line);border-radius:5px;padding:1px 6px;margin-inline-end:6px}
.sbox-empty{padding:18px 14px;font-size:13px;color:var(--muted)}
.demo-sec{padding:34px 0 34px}
.demo-card{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:center;border:1px solid var(--line);border-radius:14px;background:linear-gradient(180deg,var(--soft),var(--bg));padding:22px}
.demo-txt h2{font-size:22px;margin:0 0 8px;font-weight:900}
.demo-txt p{margin:0;font-size:13.5px;line-height:1.8;color:var(--muted)}
.demo-form{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.demo-form label{display:block;font-size:11.5px;font-weight:700;color:var(--muted)}
.demo-form label span{display:block;margin-bottom:5px}
.demo-form input{width:100%;box-sizing:border-box;border:1px solid var(--line);border-radius:8px;background:var(--bg);padding:9px 11px;font:inherit;font-size:13.5px;color:var(--ink)}
.demo-form .btn{grid-column:1/-1;justify-content:center}
.demo-note{grid-column:1/-1;margin:2px 0 0;font-size:11px;color:var(--faint)}
@media(max-width:820px){.demo-card{grid-template-columns:1fr;gap:14px;padding:18px}.demo-form{grid-template-columns:1fr}}
@media(max-width:520px){
  .search-open{width:30px;height:30px}.search-open svg{width:14px;height:14px}
  .nav-ask{display:none}
  .nav-demo{padding:7px 9px;font-size:11.5px}
  .sbox{padding:4vh 10px 10px}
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
