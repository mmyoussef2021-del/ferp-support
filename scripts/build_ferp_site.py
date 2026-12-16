# -*- coding: utf-8 -*-
"""مهجور — البيلد الرسمي بقى scripts/build_i18n.py (أربع لغات تحت /ferp/{ar,en,fr,tr}).

يبني موقع فيرب (متعدد الصفحات) في frontend/ferp.

إضافة فيديو جديد:
  1) ضيفه في frontend/ferp/videos.json (id, title, section, url, keywords) - الـ id هو Drive file id.
  2) حط صورته المصغرة في frontend/ferp/thumbs/<id>.jpg (https://drive.google.com/thumbnail?id=<id>&sz=w640).
  3) شغل: python3 scripts/build_ferp_site.py
     الصفحات بتتبني من جديد: صفحة الفيديو + قسمه + صفحة الفيديوهات + البحث، والمساعد بيقرا نفس الملف.
"""
import json, os, shutil, sys, html
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_content import NAV, MODULES, STATS, PROOF, FAQ, BRANCHES, COMPANY, SUPPORT, SECTION_PAGE, FERP_TREE

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / 'frontend' / 'ferp'
OUT = REPO / 'frontend' / 'ferp'
BASE = '/ferp'
SITE = 'https://ferp-support.pages.dev'
# شغّلها True لما الدومين النهائي يتحدد، عشان جوجل يفهرس الموقع
INDEXABLE = False

vids = json.load(open(SRC / 'videos.json', encoding='utf-8'))['videos']
NVID = len(vids)
STATS = [(f'{NVID}+', l) if k == '105+' else (k, l) for k, l in STATS]

SEC = [  # (اسم القسم الحقيقي في videos.json, slug, عنوان الصفحة, وحدة فيرب)
    ('الكاشير والمبيعات والرقابة', 'pos', 'نقاط البيع', 'pos'),
    ('المخزون والمشتريات', 'inventory', 'المخزون والمشتريات', 'inventory'),
    ('الحسابات', 'accounting', 'الحسابات', 'accounting'),
    ('الكول سنتر والأوردر أونلاين', 'callcenter', 'الكول سنتر والأوردر أونلاين', 'callcenter'),
    ('الموارد البشرية', 'hr', 'الموارد البشرية', 'hr'),
    ('التكلفة والتسعير', 'costing', 'التكلفة والتسعير والتقارير', 'reports'),
]
SEC_NAME = {s[0]: s for s in SEC}
COUNTS = {}
for v in vids:
    COUNTS[v['section']] = COUNTS.get(v['section'], 0) + 1
for i, v in enumerate(vids, 1):
    v['n'] = i
    v['slug'] = f"video-{i}"
    v['sec_slug'] = SEC_NAME[v['section']][1]
    v['thumb'] = f"{BASE}/assets/thumbs/{v['id']}.jpg"

# ---------------- صور
(OUT / 'assets' / 'img').mkdir(parents=True, exist_ok=True)
(OUT / 'assets' / 'thumbs').mkdir(parents=True, exist_ok=True)
for src, dst in [(SRC / 'photos' / 'ferp_logo_banner.png', 'ferp-logo.png'),
                 (SRC / 'photos' / 'ultimate_logo_small.png', 'ultimate.png')]:
    shutil.copy(src, OUT / 'assets' / 'img' / dst)
made = 0
for v in vids:
    dst = OUT / 'assets' / 'thumbs' / f"{v['id']}.jpg"
    if dst.exists():
        continue
    src = SRC / 'thumbs' / f"{v['id']}.jpg"
    if src.exists():
        im = Image.open(src).convert('RGB')
        im.thumbnail((480, 270))
        im.save(dst, 'JPEG', quality=76, optimize=True, progressive=True)
        made += 1
print('thumbs built', made)


# ---------------- توافق مع اللينكات القديمة (روابط قسم الشرح في الصفحة القديمة)
LEGACY_JS = """(function(){var m={'#about':'company/','#company':'company/','#contact':'contact/','#explain':'videos/','#featured':'videos/','#references':'company/','#grp-1':'videos/s/costing/','#grp-2':'videos/s/accounting/','#grp-3':'videos/s/pos/','#grp-4':'videos/s/callcenter/','#grp-5':'videos/s/inventory/','#grp-6':'videos/s/hr/'};var h=(location.hash||'').toLowerCase();var t=m[h];if(t){location.replace('/ferp/'+t);}})();
"""
(OUT / 'assets' / 'legacy.js').write_text(LEGACY_JS, encoding='utf-8')

# ---------------- قوالب
NAVITEMS = [('الرئيسية', ''), ('فيرب', 'system/'), ('الفيديوهات', 'videos/'), ('الدعم', 'support/'),
            ('عن الشركة', 'company/'), ('تواصل معنا', 'contact/')]
FERP_PAGES = [('نظرة عامة', 'system/'), ('المميزات', 'system/features/'), ('نقاط البيع', 'system/pos/'),
              ('المخزون والمشتريات', 'system/inventory/'), ('الحسابات', 'system/accounting/'),
              ('الكول سنتر', 'system/callcenter/'), ('الموارد البشرية', 'system/hr/'), ('التقارير', 'system/reports/')]

def u(p=''):
    return f"{BASE}/{p}"

def esc(t):
    return html.escape(str(t), quote=True)

def head(title, desc, active, extra=''):
    nav = ''.join(
        f'<li><a href="{u(p)}"{" class=on" if p == active else ""}>{lbl}</a></li>'.replace('" class=on"', '" class="on"')
        for lbl, p in NAVITEMS)
    return f"""<!doctype html><html lang="ar" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — فيرب</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta property="og:title" content="{esc(title)} — فيرب"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}{BASE}/assets/img/ferp-logo.png">
<link rel="icon" href="{u('assets/img/ferp-logo.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800;900&display=swap">
<script src="{u('assets/theme.js')}"></script>
<script src="{u('assets/legacy.js')}" defer></script>
<link rel="stylesheet" href="{u('assets/style.css')}">{extra}
</head><body>
<header><div class="wrap nav">
  <a class="brand" href="{u('')}"><img src="{u('assets/img/ferp-logo.png')}" alt="فيرب" width="120" height="34">
    <span class="sub">نظام إدارة المطاعم<br>والكافيهات</span></a>
  <nav aria-label="أقسام الموقع"><ul>{nav}</ul></nav>
  <div class="nav-cta"><button class="theme-toggle" type="button" aria-pressed="false" aria-label="التبديل إلى الوضع الليلي" title="الوضع الليلي"><svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg><svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg></button><a class="btn btn-ghost btn-sm" href="{u('support/')}">الدعم</a>
    <a class="btn btn-primary btn-sm" href="{u('support/')}">اسأل مساعد فيرب</a></div>
</div></header>"""

def subnav(active):
    out = []
    for lbl, p in FERP_PAGES:
        cls = ' class="on"' if p == active else ''
        out.append(f'<a href="{u(p)}"{cls}>{lbl}</a>')
    return f'<div class="subnav"><div class="wrap in">{"".join(out)}</div></div>'

def crumbs(items):
    parts = []
    for i, (lbl, p) in enumerate(items):
        if i:
            parts.append('<span class="sep">/</span>')
        parts.append(f'<b>{lbl}</b>' if p is None or i == len(items) - 1 else f'<a href="{u(p)}">{lbl}</a>')
    return f'<div class="crumbs"><div class="wrap in">{"".join(parts)}</div></div>'

def footer():
    ferp = ''.join(f'<li><a href="{u(p)}">{l}</a></li>' for l, p in FERP_PAGES)
    vids_links = ''.join(f'<li><a href="{u("videos/s/" + s[1] + "/")}">{s[2]} <span style="color:#a7adba">({COUNTS.get(s[0], 0)})</span></a></li>' for s in SEC)
    return f"""<footer><div class="wrap">
  <div class="foot">
    <div><img src="{u('assets/img/ferp-logo.png')}" alt="فيرب" width="110" height="31">
      <p>نظام إدارة المطاعم والكافيهات: محاسبي + نقاط بيع، أونلاين وأوفلاين، مع مكتبة شرح ومساعد دعم فني.</p></div>
    <div><div class="h">فيرب</div><ul>{ferp}</ul></div>
    <div><div class="h">مكتبة الشرح</div><ul><li><a href="{u('videos/')}">كل الفيديوهات ({NVID})</a></li>{vids_links}</ul></div>
    <div><div class="h">الدعم</div><ul><li><a href="{u('support/')}">مساعد فيرب</a></li>
      <li><a href="{u('support/faq/')}">الأسئلة الشائعة</a></li><li><a href="{u('support/request/')}">اطلب دعم</a></li></ul></div>
    <div><div class="h">الشركة</div><ul><li><a href="{u('company/')}">مين إحنا</a></li>
      <li><a href="{u('company/branches/')}">الفروع والشركاء</a></li><li><a href="{u('contact/')}">تواصل معنا</a></li></ul></div>
  </div>
  <div class="copy"><span>© فيرب — مجموعة الحلول النهائية. كل الحقوق محفوظة.</span><span>ultimate-ly.com · ultimate-erp.net</span></div>
</div></footer>
<script src="{u('assets/chat.js')}" defer></script>
</body></html>"""

def write(path, text):
    d = OUT / path
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(text, encoding='utf-8')

def vrow(v):
    return (f'<a class="vrow" href="{u("videos/" + v["slug"] + "/")}"><div class="th">'
            f'<img src="{v["thumb"]}" alt="" loading="lazy" width="176" height="99"><div class="play"><span>▶</span></div></div>'
            f'<div class="meta"><h4>{esc(v["title"])}</h4><div class="tag">{esc(v["section"])} · فيديو {v["num"]}</div></div>'
            f'<span class="go">شاهد ←</span></a>')

def sec_videos(name, limit=None):
    return [v for v in vids if v['section'] == name][:limit] if limit else [v for v in vids if v['section'] == name]

# ---------------- بيانات الوحدات
MOD_MAP = [
    ('01', 'نقاط البيع', 'pos', 'الكاشير والمبيعات والرقابة',
     'واجهة الكاشير: تستقبل الطلب، تحسب التكلفة والخصم، تبعته للمطبخ، وتقفل اليوم — وكل ده بيترحّل تلقائيًا على المحاسبي.'),
    ('02', 'المخزون والمشتريات', 'inventory', 'المخزون والمشتريات',
     'أصناف ومخازن، تحويلات بين الفروع، تصنيع، جرد وتسويات، وإشعارات حد الطلب — مربوط بفواتير الشراء.'),
    ('03', 'الحسابات', 'accounting', 'الحسابات',
     'دليل محاسبي، سندات قبض وصرف، قيود يومية، إقفال يومي وتقارير مالية من العمليات اللي بتتم في النظام.'),
    ('04', 'الكول سنتر والأوردر أونلاين', 'callcenter', 'الكول سنتر والأوردر أونلاين',
     'استقبال طلبات التليفون والأوردر أونلاين، تسجيل العميل والعنوان، وربطها بالمطبخ والتوصيل.'),
    ('05', 'الموارد البشرية', 'hr', 'الموارد البشرية',
     'بيانات الموظفين، دوام وحضور بالبصمة، إجازات وسلف، واحتساب الرواتب وقيودها.'),
    ('06', 'التكلفة والتسعير والتقارير', 'reports', 'التكلفة والتسعير',
     'تكلفة الوجبة من وصفتها، هامش الربح، عروض وخصومات، وتقارير التكلفة والربحية لكل صنف.'),
]

def stat_html():
    return ''.join(f'<div class="stat"><b>{b}</b><span>{s}</span></div>' for b, s in STATS)

def proof_html():
    facts = ''.join(f'<span><b>{b}</b> {s}</span>' for b, s in PROOF)
    return f"""<div class="proof"><div class="wrap proof-in">
  <div style="display:flex;align-items:center;gap:16px"><span class="lbl">من تطوير</span>
    <img src="{u('assets/img/ultimate.png')}" alt="مجموعة الحلول النهائية" height="26"></div>
  <div class="facts">{facts}</div></div></div>"""

def branches_html():
    return ''.join(
        f'<div class="branch"><div class="flag">{f}</div><h3>{t}</h3><dl>'
        + ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in rows) + '</dl></div>'
        for f, t, rows in BRANCHES)

# ---------------- الرئيسية
def page_home():
    mods = ''.join(
        f'<a class="mod" href="{u("system/" + slug + "/")}"><div class="n">{n} · {COUNTS.get(sec, 0)} فيديو</div>'
        f'<h3>{title}</h3><p>{desc}</p><span class="more">اعرف أكتر ←</span></a>'
        for n, title, slug, sec, desc in MOD_MAP)
    latest = ''.join(vrow(v) for v in vids[:6])
    body = head('الرئيسية', f'فيرب نظام إدارة مطاعم وكافيهات: محاسبي + نقاط بيع أونلاين وأوفلاين، مع {NVID} فيديو شرح ومساعد دعم.', '') + f"""
<section class="hero"><div class="wrap hero-grid">
  <div>
    <span class="eyebrow"><span class="dot"></span> نظام واحد للمحاسبة ونقاط البيع</span>
    <h1>مطعمك كله…<br>في <em>نظام واحد</em></h1>
    <p class="lead">من فاتورة المشتريات ووصفة الوجبة، حتى الكاشير وتقارير الربحية. محاسبي + نقاط بيع، أونلاين وأوفلاين.</p>
    <div class="hero-cta"><a class="btn btn-primary" href="{u('videos/')}">شاهد شرح النظام · {NVID} فيديو</a>
      <a class="btn btn-ghost" href="{u('support/')}">اسأل مساعد فيرب</a></div>
    <div class="stats">{stat_html()}</div>
  </div>
  <div><div class="frame"><div class="bar"><i></i><i></i><i></i><span class="url">ferp — نقاط البيع</span></div>
    <img src="{vids[0]['thumb']}" alt="شاشة فيرب" width="640" height="360"></div></div>
</div></section>

{proof_html()}

<section><div class="wrap">
  <div class="sec-head"><div><div class="kicker">وحدات النظام</div>
    <h2 class="big">نظامان مرتبطان… يعملان كمنظومة واحدة</h2>
    <p class="sub">النظام المحاسبي لإدارة الحسابات والمخزون والمشتريات والموارد البشرية، ونظام نقاط البيع
      للكاشير الذي يعمل أونلاين وأوفلاين ويُزامن بياناته مع المحاسبي.</p></div>
    <a class="btn btn-ghost" href="{u('system/')}">شوف كل الوحدات</a></div>
  <div class="mods">{mods}</div>
</div></section>

<section style="background:var(--surface)"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">من مكتبة الشرح</div>
    <h2 class="big">أحدث الفيديوهات</h2>
    <p class="sub">كل فيديو خطوة واحدة… دوّر بالكلمة أو اختار القسم.</p></div>
    <a class="btn btn-ghost" href="{u('videos/')}">كل الفيديوهات</a></div>
  <div class="vlist">{latest}</div>
</div></section>

<section><div class="wrap support-row">
  <div><div class="kicker">الدعم الفني</div><h2 class="big">مساعد فيرب يجاوبك من دلائل النظام</h2>
    <p class="sub">اسأل عن أي حاجة، والمساعد يرد من دلائل فيرب نفسها ويقترح عليك الفيديو اللي يشرح النقطة بالتفصيل.
      الزرار البرتقالي تحت على الشمال موجود في كل صفحة.</p>
    <p style="margin-top:22px"><a class="btn btn-primary" href="{u('support/')}">افتح مساعد فيرب</a>
      <a class="btn btn-ghost" href="{u('support/faq/')}" style="margin-right:8px">الأسئلة الشائعة</a></p></div>
  <div class="chatbox"><div class="chathead"><span class="avatar">◍</span><div><b>مساعد فيرب</b><small>متصل</small></div></div>
    <div class="msgs"><div class="bub me">إزاي أعمل تحويل مخزني باستلام يدوي؟</div>
      <div class="bub bot">افتح شاشة «تحويل مخزني»، املأ الفرع والتاريخ ونوع التحويل، واحفظ. عند الحفظ يُخصم من المخزن المصدر
        ويُسجّل القيد في حساب وسيط، وبعدها سجّل «استلام المخزن» بالكمية الفعلية فيُضاف للوجهة ويُقفل الوسيط على صفر.</div></div>
    <div class="composer"><span class="inp">اكتب سؤالك عن فيرب…</span><span class="send">➤</span></div></div>
</div></section>

<section style="background:var(--surface)"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">عن الشركة</div><h2 class="big">{COMPANY[0]}</h2>
    <p class="sub">{COMPANY[1]}</p></div>
    <img src="{u('assets/img/ultimate.png')}" alt="الحلول النهائية" height="40"></div>
  <div class="branches">{branches_html()}</div>
</div></section>
""" + footer()
    write('', body)

# ---------------- فيرب: نظرة عامة
def page_ferp():
    tiles = ''.join(
        f'<a class="mod" href="{u("system/" + slug + "/")}"><div class="n">{n} · {COUNTS.get(sec, 0)} فيديو</div>'
        f'<h3>{title}</h3><p>{desc}</p><span class="more">اعرف أكتر ←</span></a>'
        for n, title, slug, sec, desc in MOD_MAP)
    body = head('فيرب — نظرة عامة', 'فيرب نظامان: محاسبي متكامل ونقاط بيع تعمل أونلاين وأوفلاين، وكل واحد بيغذي التاني.', 'system/') + subnav('system/') + crumbs([('الرئيسية', ''), ('فيرب', None)]) + f"""
<div class="phead"><div class="wrap"><h1>فيرب — نظرة عامة</h1>
  <p>فيرب مبني على نظامين بيشتغلوا مع بعض: <b>النظام المحاسبي</b> لإدارة الحسابات والمخزون والمشتريات والموارد البشرية،
    و<b>نظام نقاط البيع</b> للكاشير. العمليات اللي بتحصل على الكاشير بتترحّل تلقائيًا على المحاسبي،
    ونقاط البيع بتكمل شغل أوفلاين لو النت قطع وتزامن لما يرجع.</p></div></div>
<div class="wrap" style="padding:36px 0 70px">
  <div class="mods">{tiles}</div>
  <div class="sec-head" style="margin-top:44px"><div><div class="kicker">تحت النظامين</div>
    <h2 class="big">طبقة واحدة من البيانات</h2>
    <p class="sub">صنف واحد، مخزن واحد، عميل واحد — الكاشير والمحاسبي بيقروا من نفس البيانات، فمفيش تطابق يدوي ولا أرقام متكررة.</p></div></div>
  <div class="tiles">
    <div class="tile"><b>أونلاين وأوفلاين</b><span>نقاط البيع بتشتغل بدون إنترنت، وبتزامن أول ما الاتصال يرجع.</span></div>
    <div class="tile"><b>ترحيل تلقائي</b><span>كل فاتورة وكل حركة مخزن بتوصل للمحاسبي بقيودها.</span></div>
    <div class="tile"><b>مكتبة شرح كاملة</b><span>{NVID} فيديو قصير مقسّمين على ٦ أقسام، لكل خطوة في النظام.</span></div>
  </div>
  <p style="margin-top:26px"><a class="btn btn-primary" href="{u('videos/')}">اتفرج على مكتبة الشرح</a>
    <a class="btn btn-ghost" href="{u('system/features/')}" style="margin-right:8px">المميزات</a></p>
</div>""" + footer()
    write('system/', body)

# ---------------- فيرب: المميزات
def page_features():
    groups = ''
    for n, title, slug, sec, desc in MOD_MAP:
        lis = ''.join(f'<li style="font-size:12.5px;color:var(--muted)">▪ {esc(v["title"])}</li>' for v in sec_videos(sec, 3))
        groups += f"""<div class="feat"><h4>{title}</h4><p>{desc}</p>
      <ul style="list-style:none;margin-top:10px;display:grid;gap:6px">{lis}</ul>
      <a class="more" href="{u('system/' + slug + '/')}" style="font-size:12px;font-weight:700;color:var(--accent);display:inline-block;margin-top:10px">صفحة القسم ←</a></div>"""
    body = head('مميزات فيرب', 'أهم قدرات فيرب: نقاط بيع، مخزون، حسابات، كول سنتر، موارد بشرية، وتكلفة وتسعير.', 'system/features/') + subnav('system/features/') + crumbs([('الرئيسية', ''), ('فيرب', 'system/'), ('المميزات', None)]) + f"""
<div class="phead"><div class="wrap"><h1>مميزات فيرب</h1>
  <p>كل وحدة في فيرب معمولة على شغل المطاعم والكافيهات بالتحديد، ومربوطة بباقي الوحدات من غير تطابق يدوي.
    تحت كل وحدة أهم الخطوات اللي بيشرحها مكتبة الشرح.</p></div></div>
<div class="wrap" style="padding:36px 0 70px"><div class="fgrid">{groups}</div></div>""" + footer()
    write('system/features/', body)

# ---------------- صفحات أقسام فيرب
SECTION_LEAD = {
    'pos': 'نقاط البيع هي واجهة الكاشير في فيرب: بتستقبل الطلب، تحسب التكلفة والخصم، تبعته للمطبخ، وتقفل اليوم — '
           'وكل ده بيترحّل تلقائيًا على المحاسبي. وبتشتغل أوفلاين لو النت قطع، وتزامن لما يرجع.',
    'inventory': 'المخزون في فيرب ماشي مع المشتريات: فاتورة الشراء بتدخل الكمية والتكلفة، والتحويلات بين الفروع بتفضل متسجلة، '
                 'والجرد والتسويات بتضبط الأرصدة، وإشعارات حد الطلب بتنبّه قبل ما الصنف يخلص.',
    'accounting': 'الحسابات هي اللي بتستقبل كل حركة في النظام: دليل حسابات، سندات قبض وصرف، قيود يومية، وإقفال يومي — '
                  'وتقارير مالية بتتقرأ من نفس العمليات اللي حصلت على الكاشير والمخزن.',
    'callcenter': 'الكول سنتر بيستقبل طلبات التليفون والأوردر أونلاين: يسجّل العميل والعنوان والطلب، ويربطه بالمطبخ والتوصيل، '
                  'ويتابع حالة كل أوردر لحد التسليم.',
    'hr': 'الموارد البشرية في فيرب: بيانات الموظفين، دوام وحضور بالبصمة، إجازات وسلف، واحتساب الرواتب وقيودها في المحاسبي.',
    'reports': 'التكلفة والتسعير: تكلفة كل وجبة من وصفتها، هامش الربح لكل صنف، العروض والخصومات، وتقارير الربحية — '
               'عشان تعرف تكسب كام من كل طبق فعلًا.',
}

def sec_slug_of(sec):
    return SEC_NAME[sec][1]

def page_section(n, title, slug, sec, desc):
    sv = sec_videos(sec)
    rows = ''.join(vrow(v) for v in sv[:8])
    steps = ''.join(
        f'<a class="step" href="{u("videos/" + v["slug"] + "/")}" style="text-decoration:none"><b>{v["num"]}</b>'
        f'<p><strong>{esc(v["title"])}</strong>فيديو شرح من قسم {esc(v["section"])}.</p></a>'
        for v in sv[:6])
    tree = (f'<a href="{u("system/")}">نظرة عامة</a><a href="{u("system/features/")}">المميزات</a>'
            + ''.join(f'<a href="{u("system/" + s + "/")}"' + (' class="on"' if s == slug else '') + f'>{t}<span>{COUNTS.get(ss, 0)}</span></a>'
                      for nn, t, s, ss, dd in MOD_MAP)
            + f'<a href="{u("videos/")}">كل الفيديوهات <span>{NVID}</span></a><a href="{u("support/")}">مساعد الدعم</a>')
    others = ''.join(f'<a class="tile" href="{u("system/" + s + "/")}"><b>{t}</b><span>صفحة القسم</span></a>'
                     for nn, t, s, ss, dd in MOD_MAP if s != slug)
    body = head(title, desc, f'system/{slug}/') + subnav(f'system/{slug}/') + crumbs([('الرئيسية', ''), ('فيرب', 'system/'), (title, None)]) + f"""
<div class="phead"><div class="wrap"><h1>{title}</h1><p>{SECTION_LEAD.get(slug, desc)}</p>
  <p style="margin-top:10px;font-size:13px;color:var(--muted)">القسم ده فيه <b>{len(sv)}</b> فيديو شرح في مكتبة فيرب.</p></div></div>
<div class="wrap withtree">
  <aside class="tree"><div class="h">شجرة فيرب</div>{tree}</aside>
  <div class="content">
    <h2>أهم خطوات القسم</h2>
    <div class="steps">{steps}</div>
    <div class="sec-title" style="margin-top:32px"><h3>فيديوهات {title}</h3>
      <a href="{u('videos/s/' + sec_slug_of(sec) + '/')}">كل فيديوهات القسم ←</a></div>
    <div class="vlist">{rows}</div>
    <div class="sec-title" style="margin-top:34px"><h3>أقسام تانية</h3></div>
    <div class="tiles">{others}</div>
  </div>
</div>""" + footer()
    write(f'system/{slug}/', body)

# ---------------- الفيديوهات
def page_videos():
    chips = ('<span class="chip on" data-sec="">كل الأقسام <b>{NVID}</b></span>'
             + ''.join(f'<span class="chip" data-sec="{esc(s[0])}">{s[2]} <b>{COUNTS.get(s[0], 0)}</b></span>' for s in SEC))
    sec_links = ''.join(f'<a class="tile" href="{u("videos/s/" + s[1] + "/")}"><b>{s[2]}</b><span>{COUNTS.get(s[0], 0)} فيديو شرح</span></a>' for s in SEC)
    data = json.dumps([{'title': v['title'], 'section': v['section'], 'num': v['num'], 'href': u('videos/' + v['slug'] + '/'),
                        'thumb': v['thumb'], 'keywords': v.get('keywords', [])} for v in vids], ensure_ascii=False)
    body = head('مكتبة الفيديوهات', f'{NVID} فيديو قصير يشرحوا كل خطوة في فيرب، مقسّمين على ٦ أقسام، مع بحث فوري.',
                'videos/') + crumbs([('الرئيسية', ''), ('الفيديوهات', None)]) + f"""
<div class="phead"><div class="wrap"><h1>مكتبة الفيديوهات</h1>
  <p>{NVID} فيديو قصير… كل فيديو يشرح خطوة في النظام. مقسّمة على أقسام النظام الستة، وتقدر تدوّر بالكلمة.</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="toolbar"><label class="search" style="cursor:text">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>
      <input id="vq" type="search" placeholder="دوّر على فيديو… (مثال: تحويل مخزني)" aria-label="ابحث في الفيديوهات"
        style="border:0;outline:none;background:transparent;font:inherit;color:inherit;flex:1;min-width:0">
    </label>
    <span class="chip">النتايج: <b id="vcount">{NVID}</b></span></div>
  <div class="chips" style="margin-bottom:26px">{chips}</div>
  <div class="vlist" id="vlist">{''.join(vrow(v) for v in vids)}</div>
  <p id="vempty" hidden style="text-align:center;color:var(--muted);font-size:13.5px;padding:30px 0">
    مفيش فيديو بالكلمة دي. جرّب كلمة تانية أو اختار قسم من فوق.</p>
  <div class="sec-title" style="margin-top:40px"><h3>أقسام المكتبة</h3></div>
  <div class="tiles">{sec_links}</div>
</div>
<script type="application/json" id="vdata">{data}</script>
<script src="{u('assets/app.js')}" defer></script>""" + footer()
    write('videos/', body)

def page_videos_section(sname, slug, title):
    sv = sec_videos(sname)
    lead = SECTION_LEAD.get({'pos': 'pos', 'inventory': 'inventory', 'accounting': 'accounting',
                             'callcenter': 'callcenter', 'hr': 'hr', 'costing': 'reports'}[slug], '')
    body = head(title, f'{len(sv)} فيديو شرح من قسم {title} في مكتبة فيرب.', 'videos/') + crumbs(
        [('الرئيسية', ''), ('الفيديوهات', 'videos/'), (title, None)]) + f"""
<div class="phead"><div class="wrap"><h1>{title}</h1>
  <p>{lead}</p>
  <p style="margin-top:10px;font-size:13px;color:var(--muted)">{len(sv)} فيديو في القسم ده.</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="toolbar"><a class="btn btn-ghost btn-sm" href="{u('videos/')}">→ كل الفيديوهات</a>
    <span class="chip on">{title} <b>{len(sv)}</b></span></div>
  <div class="vlist">{''.join(vrow(v) for v in sv)}</div>
</div>""" + footer()
    write(f'videos/s/{slug}/', body)

def page_video(v):
    same = [x for x in sec_videos(v['section']) if x['n'] != v['n']][:4]
    idx = vids.index(v)
    prev_v = vids[idx - 1] if idx > 0 else None
    next_v = vids[idx + 1] if idx < len(vids) - 1 else None
    nav_links = ''
    if prev_v:
        nav_links += f'<a href="{u("videos/" + prev_v["slug"] + "/")}" style="color:var(--muted)">→ {esc(prev_v["title"])}</a>'
    if next_v:
        nav_links += f'<a href="{u("videos/" + next_v["slug"] + "/")}" style="color:var(--accent)">{esc(next_v["title"])} ←</a>'
    mod_slug = SEC_NAME[v['section']][3]
    desc_html = esc(v.get('desc') or f"الفيديو ده بيشرح خطوة «{v['title']}» جوه {v['section']} في فيرب.")
    if v.get('src'):
        player_html = ('<div class="player"><video controls controlslist="nodownload" disablepictureinpicture oncontextmenu="return false" preload="none" playsinline '
                       f'poster="{v["thumb"]}" '
                       'style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#0b0f1a">'
                       f'<source src="{v["src"]}" type="video/mp4">المتصفح بتاعك مش بيدعم تشغيل الفيديو.</video></div>')
    else:
        player_html = ('<div class="player"><button class="cover" '
                       f'data-id="{v["id"]}" aria-label="شاهد الفيديو" '
                       f'style="background-image:url(\'{v["thumb"]}\')"><span>▶</span></button></div>')
    body = head(v['title'], f'فيديو شرح: {v["title"]} — قسم {v["section"]} من مكتبة فيرب.', 'videos/') + crumbs(
        [('الرئيسية', ''), ('الفيديوهات', 'videos/'), (SEC_NAME[v['section']][2], f'videos/s/{v["sec_slug"]}/'), (v['title'], None)]) + f"""
<div class="wrap" style="padding:28px 0 70px;max-width:1000px">
  {player_html}
  <div style="margin-top:22px;display:flex;justify-content:space-between;gap:20px;align-items:flex-start;flex-wrap:wrap">
    <div style="flex:1;min-width:260px">
      <h1 style="font-size:24px;font-weight:900;line-height:1.4">{esc(v['title'])}</h1>
      <p style="font-size:12.5px;color:var(--muted);margin-top:8px">
        <a href="{u('videos/s/' + v['sec_slug'] + '/')}" style="color:var(--accent);font-weight:700">{esc(v['section'])}</a>
        · {('فيديو ' + v['num'] + ' من ' + str(NVID)) if v['num'] else ('من أصل ' + str(NVID) + ' فيديو')}</p>
    </div>
    <a class="btn btn-ghost btn-sm" href="{u('support/')}">اسأل مساعد فيرب عن النقطة دي</a>
  </div>
  <p style="font-size:14px;line-height:1.95;color:var(--muted);margin-top:18px;max-width:760px">
    {desc_html}
    لو محتاج تفاصيل أكتر عن القسم كله، افتح <a href="{u('system/' + mod_slug + '/')}" style="color:var(--accent);font-weight:700">صفحة القسم</a>،
    أو اسأل مساعد فيرب وهيرشّحلك الفيديو والخطوات.</p>
  <div class="sec-title" style="margin-top:34px"><h3>فيديوهات قريبة</h3>
    <a href="{u('videos/s/' + v['sec_slug'] + '/')}">كل فيديوهات {esc(SEC_NAME[v['section']][2])} ←</a></div>
  <div class="vlist">{''.join(vrow(x) for x in same)}</div>
  <div style="display:flex;justify-content:space-between;gap:16px;margin-top:28px;font-size:13.5px;font-weight:700;flex-wrap:wrap">{nav_links}</div>
</div>
<script src="{u('assets/app.js')}" defer></script>""" + footer()
    write(f'videos/{v["slug"]}/', body)

# ---------------- الدعم
def page_support():
    rows = ''.join(f'<div class="row"><span>{k}</span><b>{v}</b></div>' for k, v in SUPPORT)
    body = head('مساعد فيرب — الدعم', 'مساعد فيرب يجاوب أسئلة النظام من دلائل فيرب، مع بيانات التواصل وطلب الدعم.',
                'support/') + crumbs([('الرئيسية', ''), ('الدعم', None)]) + f"""
<div class="phead"><div class="wrap"><h1>مساعد فيرب</h1>
  <p>اسأل عن أي حاجة في النظام — نقاط البيع، المخزون، الحسابات، الموارد البشرية — والمساعد يجاوبك من دلائل فيرب نفسها،
    ويقترح عليك الفيديو اللي يشرح النقطة.</p></div></div>
<div class="wrap support-row" style="padding:36px 0 70px">
  <div class="chatbox" id="sup">
    <div class="chathead"><span class="avatar">◍</span><div><b>مساعد فيرب</b><small>متصل</small></div></div>
    <div class="msgs" id="sup-msgs"><div class="bub bot">أهلًا، أنا مساعد فيرب. اسأل عن أي حاجة في النظام وأنا أجاوبك وأرشّحلك الفيديو.</div></div>
    <form class="composer" id="sup-form"><input class="inp" id="sup-q" type="text" placeholder="اكتب سؤالك عن فيرب…"
      aria-label="سؤالك" style="border:1px solid var(--line);background:var(--bg)">
      <button class="send" type="submit" aria-label="إرسال">➤</button></form>
  </div>
  <div>
    <div class="contact-card"><div class="h">تحتاج حد من الفريق؟</div>{rows}</div>
    <div style="margin-top:16px;display:grid;gap:10px">
      <a class="tile" href="{u('support/faq/')}"><b>الأسئلة الشائعة</b><span>أشهر أسئلة العملاء وإجاباتها.</span></a>
      <a class="tile" href="{u('support/request/')}"><b>اطلب دعم</b><span>لو محتاج حد من فريق الدعم يتواصل معاك.</span></a>
    </div>
  </div>
</div>
<script src="{u('assets/support-chat.js')}" defer></script>""" + footer()
    write('support/', body)

def page_faq():
    faq = ''.join(f'<details class="faqq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
    body = head('الأسئلة الشائعة', 'أسئلة شائعة عن فيرب وإجاباتها من فريق الدعم.', 'support/') + crumbs(
        [('الرئيسية', ''), ('الدعم', 'support/'), ('الأسئلة الشائعة', None)]) + f"""
<div class="phead"><div class="wrap"><h1>الأسئلة الشائعة</h1>
  <p>أشهر الأسئلة اللي بتوصلنا. لو سؤالك مش هنا، اسأل مساعد فيرب أو اطلب دعم.</p></div></div>
<div class="wrap" style="padding:32px 0 70px;max-width:860px">{faq}
  <p style="margin-top:22px"><a class="btn btn-primary" href="{u('support/')}">اسأل مساعد فيرب</a>
    <a class="btn btn-ghost" href="{u('support/request/')}" style="margin-right:8px">اطلب دعم</a></p></div>""" + footer()
    write('support/faq/', body)

def page_request():
    rows = ''.join(f'<div class="row"><span>{k}</span><b>{v}</b></div>' for k, v in SUPPORT)
    steps = ''.join(f'<div class="step"><b>{i}</b><p><strong>{t}</strong>{d}</p></div>' for i, (t, d) in enumerate([
        ('اسأل مساعد فيرب الأول', 'أغلب الأسئلة بتتحل في دقيقة — والمساعد بيرشّح الفيديو اللي يشرح النقطة.'),
        ('لو محتاج حد من الفريق', 'اتصل أو ابعت واتساب على الأرقام اللي تحت، واذكر اسم المطعم والفرع.'),
        ('وصف المشكلة بالتفصيل', 'الشاشة اللي فيها المشكلة، والخطوات اللي عملتها، ورقم الفاتورة أو المستند لو موجود.'),
        ('متابعة', 'فريق الدعم بيرد في مواعيد العمل، وبيتابع معاك لحد ما المشكلة تتحل.'),
    ], 1))
    body = head('اطلب دعم', 'قنوات التواصل مع فريق دعم فيرب وخطوات طلب الدعم.', 'support/') + crumbs(
        [('الرئيسية', ''), ('الدعم', 'support/'), ('اطلب دعم', None)]) + f"""
<div class="phead"><div class="wrap"><h1>اطلب دعم</h1>
  <p>مساعد فيرب بيحل أغلب الأسئلة فورًا. لو محتاج حد من الفريق، دي الخطوات وبيانات التواصل.</p></div></div>
<div class="wrap support-row" style="padding:32px 0 70px">
  <div class="steps">{steps}</div>
  <div>
    <div class="contact-card"><div class="h">بيانات التواصل</div>{rows}</div>
    <div class="note" style="margin-top:16px">مواعيد العمل: من الأحد للخميس. لو بعت خارج المواعيد، فريق الدعم هيرد أول يوم عمل.</div>
  </div>
</div>""" + footer()
    write('support/request/', body)

# ---------------- الشركة والتواصل
def page_company():
    facts = ''.join(f'<div class="tile"><b style="font-size:24px">{b}</b><span>{s}</span></div>' for b, s in PROOF)
    body = head('عن الشركة', COMPANY[0], 'company/') + crumbs([('الرئيسية', ''), ('عن الشركة', None)]) + f"""
<div class="phead"><div class="wrap"><h1>{COMPANY[0]}</h1><p>{COMPANY[1]}</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="tiles">{facts}</div>
  <div class="sec-title" style="margin-top:36px"><h3>الفروع</h3>
    <a href="{u('company/branches/')}">تفاصيل الفروع والشركاء ←</a></div>
  <div class="branches">{branches_html()}</div>
</div>""" + footer()
    write('company/', body)

def page_branches():
    body = head('الفروع والشركاء', 'فروع مجموعة الحلول النهائية في ليبيا ومصر والسعودية، وشركاؤها.', 'company/') + crumbs(
        [('الرئيسية', ''), ('عن الشركة', 'company/'), ('الفروع والشركاء', None)]) + f"""
<div class="phead"><div class="wrap"><h1>الفروع والشركاء</h1>
  <p>فيرب من تطوير مجموعة الحلول النهائية — موجودة في ليبيا ومصر، وبتخدم عملاء في ٢٩ دولة بـ٦ لغات.</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="branches">{branches_html()}</div>
  <div class="note" style="margin-top:22px">للتواصل مع أقرب فرع، افتح <a href="{u('contact/')}" style="color:var(--accent-ink);font-weight:800">صفحة تواصل معنا</a>.</div>
</div>""" + footer()
    write('company/branches/', body)

def page_contact():
    rows = ''.join(f'<div class="row"><span>{k}</span><b>{v}</b></div>' for k, v in SUPPORT)
    body = head('تواصل معنا', 'بيانات التواصل مع فيرب ومجموعة الحلول النهائية في ليبيا ومصر.', 'contact/') + crumbs(
        [('الرئيسية', ''), ('تواصل معنا', None)]) + f"""
<div class="phead"><div class="wrap"><h1>تواصل معنا</h1>
  <p>فروع مجموعة الحلول النهائية في ليبيا ومصر، وبيانات التواصل مع فريق فيرب.</p></div></div>
<div class="wrap" style="padding:32px 0 70px">
  <div class="branches">{branches_html()}</div>
  <div class="contact-card" style="margin-top:22px;max-width:560px"><div class="h">فريق فيرب</div>{rows}</div>
</div>""" + footer()
    write('contact/', body)

# ---------------- تشغيل
page_home(); page_ferp(); page_features()
for n, title, slug, sec, desc in MOD_MAP:
    page_section(n, title, slug, sec, desc)
page_videos()
for sname, slug, title, modslug in SEC:
    page_videos_section(sname, slug, title)
for v in vids:
    page_video(v)
page_support(); page_faq(); page_request()
page_company(); page_branches(); page_contact()

pages = list(OUT.rglob('index.html'))
print('pages:', len(pages))
print('videos:', len(vids))

# canonical + Open Graph + Twitter + JSON-LD + sitemap.xml + robots.txt
# (the host comes from SITE above)
try:
    from build_seo import apply as apply_seo
    print('seo:', apply_seo(OUT, SITE, INDEXABLE))
except Exception as exc:  # never fail a build over the tags
    print('seo skipped:', exc)
