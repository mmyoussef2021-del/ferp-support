# -*- coding: utf-8 -*-
import json, os, shutil, sys, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from i18n_content import C
from i18n_pages import MODS, LEADS, STATS, PROOF, FAQ, BRANCHES, COMPANY, SUPPORT, SEC_AR, TAWK, WA

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / 'frontend' / 'ferp'
OUT = Path(os.environ.get('FERP_OUT') or (REPO / 'frontend' / 'ferp'))
PREFIX = (os.environ.get('FERP_PREFIX', '/ferp') or '').rstrip('/')
LANGS = ['ar', 'en', 'fr', 'tr']
ALL = json.load(open(SRC / 'videos_i18n.json', encoding='utf-8'))

def esc(t): return html.escape(str(t), quote=True)


def page_paths(lang):
    vids = ALL[lang]
    secs = [('pos', 'pos'), ('inventory', 'inventory'), ('accounting', 'accounting'), ('hr', 'hr'), ('costing', 'reports')]
    if lang == 'ar':
        secs = [('pos', 'pos'), ('inventory', 'inventory'), ('accounting', 'accounting'), ('callcenter', 'callcenter'), ('hr', 'hr'), ('costing', 'reports')]
    paths = {"", "videos/", "system/", "system/features/", "support/", "support/faq/", "support/request/",
             "company/", "company/branches/", "contact/"}
    for i in range(1, len(vids) + 1):
        paths.add(f"videos/video-{i}/")
    for s, _ in secs:
        paths.add(f"videos/s/{s}/")
    for n, t, slug, sec, desc in MODS[lang]:
        paths.add(f"system/{slug}/")
    return paths


PAGES_ALL = {l: page_paths(l) for l in LANGS}

def base(lang): return f'{PREFIX}/{lang}'

def build_lang(lang):
    T = C[lang]
    B = base(lang)
    vids = ALL[lang]
    SECS = [('pos', 'pos'), ('inventory', 'inventory'), ('accounting', 'accounting'), ('hr', 'hr'), ('costing', 'reports')]
    if lang == 'ar':
        SECS = [('pos', 'pos'), ('inventory', 'inventory'), ('accounting', 'accounting'), ('callcenter', 'callcenter'), ('hr', 'hr'), ('costing', 'reports')]
    VSLUG = {'pos': 'pos', 'inventory': 'inventory', 'accounting': 'accounting', 'callcenter': 'callcenter', 'hr': 'hr', 'reports': 'costing'}
    SEC_TITLE = {VSLUG[s]: t for (n, t, s, sec, d) in MODS[lang]}
    COUNTS = {}
    for v in vids:
        COUNTS[v['section']] = COUNTS.get(v['section'], 0) + 1
    for i, v in enumerate(vids, 1):
        v['n'] = i
        v['slug'] = f'video-{i}'
        v['sec_slug'] = {'pos': 'pos', 'inventory': 'inventory', 'accounting': 'accounting', 'callcenter': 'callcenter', 'hr': 'hr', 'costing': 'costing'}[v.get('sec') or next(s[0] for s in SECS if SEC_AR[s[0]] == v['section'])]
        v['thumb'] = f'{B}/assets/thumbs/{v["id"]}.jpg'
        v['sec_label'] = None
    NVID = len(vids)
    NSEC = len(SECS)
    PAGES = PAGES_ALL
    for v in vids:
        v['sec_label'] = SEC_TITLE[v['sec_slug']]

    def lang_target(code, path, sec_slug=None):
        paths = PAGES.get(code, set())
        # صفحة فيديو: نروح لقسم نفس الموضوع في اللغة التانية (ترقيم الفيديوهات مختلف بين اللغات)
        if sec_slug and f'videos/s/{sec_slug}/' in paths:
            return f'{PREFIX}/{code}/videos/s/{sec_slug}/'
        if path in paths:
            return f'{PREFIX}/{code}/{path}'
        return f'{PREFIX}/{code}/'

    def u(p=''): return f'{B}/{p}'

    NAV = [(T['nav'][i], p) for i, p in enumerate(['', 'system/', 'videos/', 'support/', 'company/', 'contact/'])]

    def head(title, desc, active, path='', sec_slug=None, extra=''):
        def _sw():
            out = []
            for code, label, full in [('ar', 'AR', 'العربية'), ('en', 'EN', 'English'), ('fr', 'FR', 'Français'), ('tr', 'TR', 'Türkçe')]:
                tgt = f'{PREFIX}/{code}/' if code == lang else lang_target(code, path, sec_slug)
                cls = ' class="on"' if code == lang else ''
                out.append(f'<a href="{tgt}" hreflang="{code}" title="{full}" aria-label="{full}"{cls}>{label}</a>')
            return '<div class="lang-sw">' + ''.join(out) + '</div>'

        def _a(lbl, p):
            cls = ' class="on"' if p == active else ''
            return f'<li><a href="{u(p)}"{cls}>{lbl}</a></li>'
        nav = ''.join(_a(lbl, p) for lbl, p in NAV)
        return f'''<!doctype html><html lang="{lang}" dir="{T["dir"]}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — FERP</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta property="og:title" content="{esc(title)} — FERP"><meta property="og:description" content="{esc(desc)}">
<link rel="icon" href="{u('assets/img/ferp-logo.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800;900&display=swap">
<script src="{u('assets/theme.js')}"></script>
<link rel="stylesheet" href="{u('assets/style.css')}">{extra}
</head><body>
<header><div class="wrap nav">
  <a class="brand" href="{u('')}"><img src="{u('assets/img/ferp-logo.png')}" alt="FERP" width="120" height="34">
    <span class="sub">{T["brand_sub"]}</span></a>
  <nav aria-label="{esc(T["nav"][0])}"><ul>{nav}</ul></nav>
  <div class="nav-cta"><button class="search-open" type="button" aria-label="{esc(T["search_btn"])}" title="{esc(T["search_btn"])}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg></button>{_sw()}<button class="theme-toggle" type="button" aria-pressed="false" data-dark="{esc(T["theme_dark"])}" data-light="{esc(T["theme_light"])}" aria-label="{esc(T["theme_dark"])}" title="{esc(T["theme_dark"])}"><svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg><svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg></button>
    <a class="btn btn-ghost btn-sm nav-ask" href="{u('support/')}">{esc(T["btn_ask"])}</a>
    <a class="btn btn-primary btn-sm nav-demo" href="#demo">{esc(T["demo_btn"])}</a></div>
</div></header>'''

    def demo_block():
        wa = 'https://wa.me/2010299927423'
        return f'''<section class="demo-sec" id="demo"><div class="wrap">
  <div class="demo-card">
    <div class="demo-txt"><h2>{esc(T["demo_title"])}</h2><p>{esc(T["demo_sub"])}</p></div>
    <form class="demo-form" data-wa="{wa}" data-msg="{esc(T["demo_msg"])}" data-note="{esc(T["demo_note"])}">
      <label><span>{esc(T["demo_name"])}</span><input name="name" type="text" autocomplete="organization" required maxlength="80"></label>
      <label><span>{esc(T["demo_city"])}</span><input name="city" type="text" autocomplete="address-level2" required maxlength="60"></label>
      <button class="btn btn-primary" type="submit">{esc(T["demo_send"])}</button>
      <p class="demo-note">{esc(T["demo_note"])}</p>
    </form>
  </div>
</div></section>'''

    def search_box():
        return f'''<div class="sbox" id="sbox" hidden><div class="sbox-in" role="dialog" aria-modal="true" aria-label="{esc(T["search_title"])}">
  <div class="sbox-bar"><input id="sq" type="search" placeholder="{esc(T["search_ph"])}" aria-label="{esc(T["search_ph"])}" autocomplete="off">
    <button class="sbox-x" type="button" aria-label="{esc(T["search_close"])}">×</button></div>
  <div class="sbox-out" id="sout"></div>
</div></div>'''

    def footer():
        fp = ''.join(f'<li><a href="{u(p)}">{l}</a></li>' for l, p in T['ferp_pages'])
        vl = ''.join(f'<li><a href="{u("videos/s/" + s + "/")}">{esc(SEC_TITLE[s])} <span style="color:#a7adba">({COUNTS.get(SEC_AR[s], 0)})</span></a></li>' for s, _ in SECS)
        sp = ''.join(f'<li><a href="{u(p)}">{l}</a></li>' for l, p in zip(T['foot_support'], ['support/', 'support/faq/', 'support/request/']))
        cp = ''.join(f'<li><a href="{u(p)}">{l}</a></li>' for l, p in zip(T['foot_company'], ['company/', 'company/branches/', 'contact/']))
        return demo_block() + search_box() + f'''<footer><div class="wrap">
  <div class="foot">
    <div><img src="{u('assets/img/ferp-logo.png')}" alt="FERP" width="110" height="31"><p>{esc(T["foot_desc"])}</p></div>
    <div><div class="h">{esc(T["foot_cols"][0])}</div><ul>{fp}</ul></div>
    <div><div class="h">{esc(T["foot_cols"][1])}</div><ul><li><a href="{u('videos/')}">{esc(T["foot_videos_all"])} ({NVID})</a></li>{vl}</ul></div>
    <div><div class="h">{esc(T["foot_cols"][2])}</div><ul>{sp}</ul></div>
    <div><div class="h">{esc(T["foot_cols"][3])}</div><ul>{cp}</ul></div>
  </div>
  <div class="copy"><span>{esc(T["foot_copy"])}</span><span>ultimate-ly.com · ultimate-erp.net</span></div>
</div></footer>
<script>window.L10N={json.dumps({k: T[k] for k in ["dir","watch","video","all_areas","results","search_ph","no_results","assistant_greet","assistant_typing","assistant_title","assistant_online","assistant_fallback","assistant_team","assistant_chat","video_player_title"]}, ensure_ascii=False)};</script>
<script src="{u('assets/search.js')}" defer></script><script src="{u('assets/site.js')}" defer></script>
</body></html>'''

    def subnav(active):
        def _s(l, p):
            cls = ' class="on"' if p == active else ''
            return f'<a href="{u(p)}"{cls}>{l}</a>'
        return '<div class="subnav"><div class="wrap in">' + ''.join(_s(l, p) for l, p in T['ferp_pages']) + '</div></div>' 

    def crumbs(items):
        parts = []
        for i, (lbl, p) in enumerate(items):
            if i: parts.append('<span class="sep">/</span>')
            parts.append(f'<b>{lbl}</b>' if p is None or i == len(items) - 1 else f'<a href="{u(p)}">{lbl}</a>')
        return f'<div class="crumbs"><div class="wrap in">{"".join(parts)}</div></div>'

    def write(path, text):
        d = OUT / lang / path
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(text, encoding='utf-8')

    def vrow(v):
        return (f'<a class="vrow" href="{u("videos/" + v["slug"] + "/")}"><div class="th">'
                f'<img src="{v["thumb"]}" alt="" loading="lazy" width="176" height="99"><div class="play"><span>▶</span></div></div>'
                f'<div class="meta"><h4>{esc(v["title"])}</h4><div class="tag">{esc(v["sec_label"])} · {esc(T["video"])} {esc(v["num"])}</div></div>'
                f'<span class="go">{esc(T["watch"])}</span></a>')

    def sec_videos(sec_ar, limit=None):
        out = [v for v in vids if v['section'] == sec_ar]
        return out[:limit] if limit else out

    def stat_html():
        return ''.join(f'<div class="stat"><b>{b.format(n=NVID, s=NSEC)}</b><span>{s}</span></div>' for b, s in STATS[lang])

    def proof_html():
        facts = ''.join(f'<span><b>{b}</b> {s}</span>' for b, s in PROOF[lang])
        return f'''<div class="proof"><div class="wrap proof-in">
  <div style="display:flex;align-items:center;gap:16px"><span class="lbl">{esc(T["made_by"])}</span>
    <img src="{u('assets/img/ultimate.png')}" alt="Ultimate Solutions" height="26"></div>
  <div class="facts">{facts}</div></div></div>'''

    def branches_html():
        return ''.join(f'<div class="branch"><div class="flag">{f}</div><h3>{t}</h3><dl>' + ''.join(f'<dt>{k}</dt><dd>{_val(v)}</dd>' for k, v in rows) + '</dl></div>' for f, t, rows in BRANCHES[lang])

    def mods_html(extra_btn=True):
        return ''.join(f'<a class="mod" href="{u("system/" + slug + "/")}"><div class="n">{n} · {COUNTS.get(s, 0)} {esc(T["video"])}</div><h3>{esc(title)}</h3><p>{esc(desc)}</p><span class="more">{esc(T["more"])}</span></a>' for n, title, slug, s, desc in MODS[lang])

    def page_home():
        latest = ''.join(vrow(v) for v in vids[:6])
        body = head(T['nav'][0], T['lead'], '', '') + f'''
<section class="hero"><div class="wrap hero-grid">
  <div>
    <span class="eyebrow"><span class="dot"></span> {esc(T["eyebrow"])}</span>
    <h1>{T["h1"]}</h1>
    <p class="lead">{esc(T["lead"])}</p>
    <div class="hero-cta"><a class="btn btn-primary" href="{u('videos/')}">{esc(T["cta_videos"])} · {NVID} {esc(T["video"])}</a>
      <a class="btn btn-ghost" href="{u('support/')}">{esc(T["hero_btn_ask"])}</a></div>
    <div class="stats">{stat_html()}</div>
  </div>
  <div><div class="frame"><div class="bar"><i></i><i></i><i></i><span class="url">FERP — POS</span></div>
    <img src="{vids[0]['thumb']}" alt="FERP" width="640" height="360"></div></div>
</div></section>

{proof_html()}

<section><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{esc(T["kicker_mods"])}</div>
    <h2 class="big">{esc(T["h2_mods"])}</h2>
    <p class="sub">{esc(T["sub_mods"])}</p></div>
    <a class="btn btn-ghost" href="{u('system/')}">{esc(T["btn_all_mods"])}</a></div>
  <div class="mods">{mods_html()}</div>
</div></section>

<section style="background:var(--surface)"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{esc(T["kicker_latest"])}</div>
    <h2 class="big">{esc(T["h2_latest"])}</h2>
    <p class="sub">{esc(T["sub_latest"])}</p></div>
    <a class="btn btn-ghost" href="{u('videos/')}">{esc(T["btn_all_videos"])}</a></div>
  <div class="vlist">{latest}</div>
</div></section>

<section><div class="wrap support-row">
  <div><div class="kicker">{esc(T["kicker_support"])}</div><h2 class="big">{esc(T["h2_support"])}</h2>
    <p class="sub">{esc(T["sub_support"])}</p>
    <p style="margin-top:22px"><a class="btn btn-primary" href="{u('support/')}">{esc(T["btn_open_assistant"])}</a>
      <a class="btn btn-ghost" href="{u('support/faq/')}" style="margin-inline-start:8px">{esc(T["btn_faq"])}</a></p></div>
  <div class="chatbox"><div class="chathead"><span class="avatar">◍</span><div><b>{esc(T["assistant_title"])}</b><small>{esc(T["assistant_online"])}</small></div></div>
    <div class="msgs"><div class="bub me">{esc(T["chat_q"])}</div><div class="bub bot">{esc(T["chat_a"])}</div></div>
    <div class="composer"><span class="inp">{esc(T["chat_placeholder"])}</span><span class="send">➤</span></div></div>
</div></section>

<section style="background:var(--surface)"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{esc(T["kicker_company"])}</div><h2 class="big">{esc(COMPANY[lang][0])}</h2>
    <p class="sub">{esc(COMPANY[lang][1])}</p></div>
    <img src="{u('assets/img/ultimate.png')}" alt="Ultimate Solutions" height="40"></div>
  <div class="branches">{branches_html()}</div>
</div></section>
''' + footer()
        write('', body)

    def page_ferp():
        body = head(T['ferp_pages'][0][0], T['sub_mods'], 'system/', 'system/') + subnav('system/') + crumbs([(T['nav'][0], ''), (T['nav'][1], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["ferp_pages"][0][0])}</h1><p>{esc(T["sub_mods"])}</p></div></div>
<div class="wrap" style="padding:36px 0 70px">
  <div class="mods">{mods_html()}</div>
  <div class="sec-head" style="margin-top:44px"><div><div class="kicker">{esc(T["kicker_mods"])}</div>
    <h2 class="big">{esc(T["h2_mods"])}</h2><p class="sub">{esc(T["sub_mods"])}</p></div></div>
  <div class="tiles">
    <div class="tile"><b>{esc(T["nav"][1])}</b><span>{esc(T["foot_desc"])}</span></div>
  </div>
  <p style="margin-top:26px"><a class="btn btn-primary" href="{u('videos/')}">{esc(T["btn_all_videos"])}</a>
    <a class="btn btn-ghost" href="{u('system/features/')}" style="margin-inline-start:8px">{esc(T["ferp_pages"][1][0])}</a></p>
</div>''' + footer()
        write('system/', body)

    def page_features():
        groups = ''
        for n, title, slug, sec, desc in MODS[lang]:
            lis = ''.join(f'<li style="font-size:12.5px;color:var(--muted)">▪ {esc(v["title"])}</li>' for v in sec_videos(sec, 3))
            groups += f'<div class="feat"><h4>{esc(title)}</h4><p>{esc(desc)}</p><ul style="list-style:none;margin-top:10px;display:grid;gap:6px">{lis}</ul><a class="more" href="{u("system/" + slug + "/")}" style="font-size:12px;font-weight:700;color:var(--accent);display:inline-block;margin-top:10px">{esc(T["section_page"])} →</a></div>'
        body = head(T['ferp_pages'][1][0], T['sub_mods'], 'system/features/', 'system/features/') + subnav('system/features/') + crumbs([(T['nav'][0], ''), (T['nav'][1], 'system/'), (T['ferp_pages'][1][0], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["ferp_pages"][1][0])}</h1><p>{esc(T["sub_mods"])}</p></div></div>
<div class="wrap" style="padding:36px 0 70px"><div class="fgrid">{groups}</div></div>''' + footer()
        write('system/features/', body)

    def page_section(n, title, slug, sec, desc):
        sv = sec_videos(sec)
        rows = ''.join(vrow(v) for v in sv[:8])
        steps = ''.join(f'<a class="step" href="{u("videos/" + v["slug"] + "/")}" style="text-decoration:none"><b>{esc(v["num"])}</b><p><strong>{esc(v["title"])}</strong>{esc(T["from_videos"])} {esc(v["sec_label"])}.</p></a>' for v in sv[:6])
        tree = (f'<a href="{u("system/")}">{esc(T["ferp_pages"][0][0])}</a><a href="{u("system/features/")}">{esc(T["ferp_pages"][1][0])}</a>'
                + ''.join(f'<a href="{u("system/" + s + "/")}"' + (' class="on"' if s == slug else '') + f'>{esc(t)}<span>{COUNTS.get(ss, 0)}</span></a>' for nn, t, s, ss, dd in MODS[lang])
                + f'<a href="{u("videos/")}">{esc(T["btn_all_videos"])} <span>{NVID}</span></a><a href="{u("support/")}">{esc(T["btn_support"])}</a>')
        others = ''.join(f'<a class="tile" href="{u("system/" + s + "/")}"><b>{esc(t)}</b><span>{esc(T["section_page"])}</span></a>' for nn, t, s, ss, dd in MODS[lang] if s != slug)
        body = head(title, LEADS[lang].get(slug, desc), f'system/{slug}/', f'system/{slug}/') + subnav(f'system/{slug}/') + crumbs([(T['nav'][0], ''), (T['nav'][1], 'system/'), (title, None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(title)}</h1><p>{esc(LEADS[lang].get(slug, desc))}</p>
  <p style="margin-top:10px;font-size:13px;color:var(--muted)">{len(sv)} {esc(T["video"])}</p></div></div>
<div class="wrap withtree">
  <aside class="tree"><div class="h">{esc(T["tree"])}</div>{tree}</aside>
  <div class="content">
    <h2>{esc(T["top_steps"])}</h2>
    <div class="steps">{steps}</div>
    <div class="sec-title" style="margin-top:32px"><h3>{esc(T["sec_videos"])} {esc(title)}</h3>
      <a href="{u('videos/s/' + VSLUG[slug] + '/')}">{esc(T["all_sec_videos"])}</a></div>
    <div class="vlist">{rows}</div>
    <div class="sec-title" style="margin-top:34px"><h3>{esc(T["other_sections"])}</h3></div>
    <div class="tiles">{others}</div>
  </div>
</div>''' + footer()
        write(f'system/{slug}/', body)

    def page_videos():
        chips = f'<span class="chip on" data-sec="">{esc(T["all_areas"])} <b>{NVID}</b></span>' + ''.join(f'<span class="chip" data-sec="{esc(SEC_AR[s])}">{esc(SEC_TITLE[s])} <b>{COUNTS.get(SEC_AR[s], 0)}</b></span>' for s, _ in SECS)
        sec_links = ''.join(f'<a class="tile" href="{u("videos/s/" + s + "/")}"><b>{esc(SEC_TITLE[s])}</b><span>{COUNTS.get(SEC_AR[s], 0)} {esc(T["video"])}</span></a>' for s, _ in SECS)
        data = json.dumps([{'title': v['title'], 'section': v['section'], 'seclabel': v['sec_label'], 'num': v['num'], 'href': u('videos/' + v['slug'] + '/'), 'thumb': v['thumb'], 'keywords': v.get('keywords', [])} for v in vids], ensure_ascii=False)
        body = head(T['nav'][2], T['sub_latest'], 'videos/', 'videos/') + crumbs([(T['nav'][0], ''), (T['nav'][2], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["nav"][2])}</h1><p>{NVID} {esc(T["video"])} — {esc(T["sub_latest"])}</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="toolbar"><label class="search" style="cursor:text">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>
      <input id="vq" type="search" placeholder="{esc(T["search_ph"])}" aria-label="{esc(T["search_aria"])}"
        style="border:0;outline:none;background:transparent;font:inherit;color:inherit;flex:1;min-width:0"></label>
    <span class="chip">{esc(T["results"])}: <b id="vcount">{NVID}</b></span></div>
  <div class="chips" style="margin-bottom:26px">{chips}</div>
  <div class="vlist" id="vlist">{''.join(vrow(v) for v in vids)}</div>
  <p id="vempty" hidden style="text-align:center;color:var(--muted);font-size:13.5px;padding:30px 0">{esc(T["no_results"])}</p>
  <div class="sec-title" style="margin-top:40px"><h3>{esc(T["lib_sections"])}</h3></div>
  <div class="tiles">{sec_links}</div>
</div>
<script type="application/json" id="vdata">{data}</script>''' + footer()
        write('videos/', body)

    def page_videos_section(sec, slug):
        sv = sec_videos(SEC_AR[sec])
        title = SEC_TITLE[sec]
        body = head(title, f'{len(sv)} {T["video"]}', 'videos/', f'videos/s/{sec}/') + crumbs([(T['nav'][0], ''), (T['nav'][2], 'videos/'), (title, None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(title)}</h1><p>{esc(LEADS[lang].get(slug, ""))}</p>
  <p style="margin-top:10px;font-size:13px;color:var(--muted)">{len(sv)} {esc(T["video"])}</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="toolbar"><a class="btn btn-ghost btn-sm" href="{u('videos/')}">→ {esc(T["btn_all_videos"])}</a>
    <span class="chip on">{esc(title)} <b>{len(sv)}</b></span></div>
  <div class="vlist">{''.join(vrow(v) for v in sv)}</div>
</div>''' + footer()
        write(f'videos/s/{slug}/', body)

    def page_video(v):
        same = [x for x in sec_videos(v['section']) if x['n'] != v['n']][:4]
        idx = vids.index(v)
        prev_v = vids[idx - 1] if idx > 0 else None
        next_v = vids[idx + 1] if idx < len(vids) - 1 else None
        nl = ''
        if prev_v: nl += f'<a href="{u("videos/" + prev_v["slug"] + "/")}" style="color:var(--muted)">→ {esc(prev_v["title"])}</a>'
        if next_v: nl += f'<a href="{u("videos/" + next_v["slug"] + "/")}" style="color:var(--accent)">{esc(next_v["title"])} ←</a>'
        mod_slug = {'pos': 'pos', 'inventory': 'inventory', 'accounting': 'accounting', 'callcenter': 'callcenter', 'hr': 'hr', 'costing': 'reports'}[v['sec_slug']]
        desc_html = esc(v.get('desc') or f'{v["title"]} — {v["sec_label"]}')
        if v.get('src'):
            player = ('<div class="player"><video controls controlslist="nodownload" disablepictureinpicture oncontextmenu="return false" preload="none" playsinline '
                      f'poster="{v["thumb"]}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#0b0f1a">'
                      f'<source src="{u("assets/video/" + v["src"].split("/")[-1])}" type="video/mp4"></video></div>')
        else:
            player = f'<div class="player"><button class="cover" data-id="{v["id"]}" aria-label="{esc(T["watch"])}" style="background-image:url(&quot;{v["thumb"]}&quot;)"><span>▶</span></button></div>'
        numtxt = T['video_of'].format(n=esc(v['num']), t=NVID) if v['num'] else T['of_total'].format(t=NVID)
        body = head(v['title'], v['title'], 'videos/', f'videos/{v["slug"]}/', v['sec_slug']) + crumbs([(T['nav'][0], ''), (T['nav'][2], 'videos/'), (SEC_TITLE[v['sec_slug']], f'videos/s/{v["sec_slug"]}/'), (v['title'], None)]) + f'''
<div class="wrap" style="padding:28px 0 70px;max-width:1000px">
  {player}
  <div style="margin-top:22px;display:flex;justify-content:space-between;gap:20px;align-items:flex-start;flex-wrap:wrap">
    <div style="flex:1;min-width:260px">
      <h1 style="font-size:24px;font-weight:900;line-height:1.4">{esc(v["title"])}</h1>
      <p style="font-size:12.5px;color:var(--muted);margin-top:8px">
        <a href="{u('videos/s/' + v['sec_slug'] + '/')}" style="color:var(--accent);font-weight:700">{esc(v["sec_label"])}</a> · {numtxt}</p>
    </div>
    <a class="btn btn-ghost btn-sm" href="{u('support/')}">{esc(T["ask_about"])}</a>
  </div>
  <p style="font-size:14px;line-height:1.95;color:var(--muted);margin-top:18px;max-width:760px">{desc_html}
    <a href="{u('system/' + mod_slug + '/')}" style="color:var(--accent);font-weight:700">{esc(T["section_page"])}</a></p>
  <div class="sec-title" style="margin-top:34px"><h3>{esc(T["near_videos"])}</h3>
    <a href="{u('videos/s/' + v['sec_slug'] + '/')}">{esc(T["all_sec_videos"])}</a></div>
  <div class="vlist">{''.join(vrow(x) for x in same)}</div>
  <div style="display:flex;justify-content:space-between;gap:16px;margin-top:28px;font-size:13.5px;font-weight:700;flex-wrap:wrap">{nl}</div>
</div>''' + footer()
        write(f'videos/{v["slug"]}/', body)

    def _val(v):
        ltr = any(c in str(v) for c in ('+', '@')) and not any('\u0600' <= c <= '\u06ff' for c in str(v))
        return f'<b dir="ltr" style="unicode-bidi:isolate">{esc(v)}</b>' if ltr else f'<b>{esc(v)}</b>'

    def support_rows():
        return ''.join(f'<div class="row"><span>{esc(k)}</span>{_val(v)}</div>' for k, v in SUPPORT[lang])

    def page_support():
        body = head(T['nav'][3], T['support_page_lead'], 'support/', 'support/') + crumbs([(T['nav'][0], ''), (T['nav'][3], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["assistant_title"])}</h1><p>{esc(T["support_page_lead"])}</p></div></div>
<div class="wrap support-row" style="padding:36px 0 70px">
  <div class="chatbox" id="sup">
    <div class="chathead"><span class="avatar">◍</span><div><b>{esc(T["assistant_title"])}</b><small>{esc(T["assistant_online"])}</small></div></div>
    <div class="msgs" id="sup-msgs"><div class="bub bot">{esc(T["assistant_greet"])}</div></div>
    <form class="composer" id="sup-form"><input class="inp" id="sup-q" type="text" placeholder="{esc(T["chat_placeholder"])}"
      aria-label="{esc(T["chat_placeholder"])}" style="border:1px solid var(--line);background:var(--bg)">
      <button class="send" type="submit" aria-label="➤">➤</button></form>
  </div>
  <div>
    <div class="contact-card"><div class="h">{esc(T["support_team"])}</div>{support_rows()}
      <div class="row"><span>{esc(T["assistant_chat"])}</span><b><a href="{TAWK}" target="_blank" rel="noopener" style="color:var(--accent);font-weight:800">tawk.to</a></b></div></div>
    <div style="margin-top:16px;display:grid;gap:10px">
      <a class="tile" href="{u('support/faq/')}"><b>{esc(T["btn_faq"])}</b><span>{esc(T["faq_sub"])}</span></a>
      <a class="tile" href="{u('support/request/')}"><b>{esc(T["foot_support"][2])}</b><span>{esc(T["request_sub"])}</span></a>
    </div>
  </div>
</div>''' + footer()
        write('support/', body)

    def page_faq():
        faq = ''.join(f'<details class="faqq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ[lang])
        body = head(T['btn_faq'], T['support_page_lead'], 'support/', 'support/faq/') + crumbs([(T['nav'][0], ''), (T['nav'][3], 'support/'), (T['btn_faq'], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["btn_faq"])}</h1><p>{esc(T["support_page_lead"])}</p></div></div>
<div class="wrap" style="padding:32px 0 70px;max-width:860px">{faq}
  <p style="margin-top:22px"><a class="btn btn-primary" href="{u('support/')}">{esc(T["btn_open_assistant"])}</a>
    <a class="btn btn-ghost" href="{u('support/request/')}" style="margin-inline-start:8px">{esc(T["foot_support"][2])}</a></p></div>''' + footer()
        write('support/faq/', body)

    def page_request():
        steps = ''.join(f'<div class="step"><b>{i}</b><p><strong>{esc(t)}</strong>{esc(d)}</p></div>' for i, (t, d) in enumerate(T['request_steps'], 1))
        body = head(T['foot_support'][2], T['work_hours'], 'support/', 'support/request/') + crumbs([(T['nav'][0], ''), (T['nav'][3], 'support/'), (T['foot_support'][2], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["foot_support"][2])}</h1><p>{esc(T["work_hours"])}</p></div></div>
<div class="wrap support-row" style="padding:32px 0 70px">
  <div class="steps">{steps}</div>
  <div><div class="contact-card"><div class="h">{esc(T["contact_data"])}</div>{support_rows()}
    <div class="row"><span>{esc(T["assistant_chat"])}</span><b><a href="{TAWK}" target="_blank" rel="noopener" style="color:var(--accent);font-weight:800">tawk.to</a></b></div></div>
    <div class="note" style="margin-top:16px">{esc(T["work_hours"])}</div></div>
</div>''' + footer()
        write('support/request/', body)

    def page_company():
        facts = ''.join(f'<div class="tile"><b style="font-size:24px">{b}</b><span>{s}</span></div>' for b, s in PROOF[lang])
        body = head(T['nav'][4], COMPANY[lang][0], 'company/', 'company/') + crumbs([(T['nav'][0], ''), (T['nav'][4], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(COMPANY[lang][0])}</h1><p>{esc(COMPANY[lang][1])}</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="tiles">{facts}</div>
  <div class="sec-title" style="margin-top:36px"><h3>{esc(T["foot_company"][1])}</h3>
    <a href="{u('company/branches/')}">{esc(T["foot_company"][1])} →</a></div>
  <div class="branches">{branches_html()}</div>
</div>''' + footer()
        write('company/', body)

    def page_branches():
        body = head(T['foot_company'][1], COMPANY[lang][1], 'company/', 'company/branches/') + crumbs([(T['nav'][0], ''), (T['nav'][4], 'company/'), (T['foot_company'][1], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["foot_company"][1])}</h1><p>{esc(COMPANY[lang][1])}</p></div></div>
<div class="wrap" style="padding:32px 0 70px"><div class="branches">{branches_html()}</div></div>''' + footer()
        write('company/branches/', body)

    def page_contact():
        body = head(T['nav'][5], COMPANY[lang][1], 'contact/', 'contact/') + crumbs([(T['nav'][0], ''), (T['nav'][5], None)]) + f'''
<div class="phead"><div class="wrap"><h1>{esc(T["nav"][5])}</h1><p>{esc(COMPANY[lang][1])}</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="branches">{branches_html()}</div>
  <div class="contact-card" style="margin-top:22px;max-width:560px"><div class="h">FERP</div>{support_rows()}
    <div class="row"><span>{esc(T["assistant_chat"])}</span><b><a href="{TAWK}" target="_blank" rel="noopener" style="color:var(--accent);font-weight:800">tawk.to</a></b></div></div>
</div>''' + footer()
        write('contact/', body)

    page_home(); page_ferp(); page_features()
    for n, title, slug, sec, desc in MODS[lang]:
        page_section(n, title, slug, sec, desc)
    page_videos()
    for s, slug in SECS:
        page_videos_section(s, slug)
    for v in vids:
        page_video(v)
    page_support(); page_faq(); page_request()
    page_company(); page_branches(); page_contact()
    print(lang, 'pages ok, videos', NVID)

for lang in LANGS:
    build_lang(lang)

# صفحة الجذر: تحويل للعربي + روابط اللغات
root = OUT / 'index.html'
root.parent.mkdir(parents=True, exist_ok=True)
root.write_text('''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>فيرب — FERP</title>
<meta http-equiv="refresh" content="0;url=%s/ar/"><script>location.replace("%s/ar/")</script>
<style>body{font-family:'Segoe UI',Tahoma,Arial;background:#f5f3ef;color:#1d1d24;display:grid;place-items:center;min-height:100vh;margin:0}a{color:#f2762e;font-weight:700;text-decoration:none}</style></head>
<body><div style="text-align:center"><div style="font-size:22px;font-weight:900;margin-bottom:14px">فيرب — FERP</div>
<a href="%s/ar/">العربية</a> · <a href="%s/en/">English</a> · <a href="%s/fr/">Français</a> · <a href="%s/tr/">Türkçe</a></div></body></html>''' % ((PREFIX,)*6), encoding='utf-8')
print('root index ok ->', root)
