# -*- coding: utf-8 -*-
"""v6: يضيف «اطلب ديمو» + خانة البحث على الصفحات المبنية نفسها (بدون إعادة توليد).

الشغل بيتم على frontend/ferp/<lang>/**/index.html كما هي (بتحافظ على SEO والنصوص المصقولة).
idempotent: لو العلامة موجودة مبيضيفش تاني.
"""
import os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from i18n_content import C

REPO = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get('FERP_OUT') or (REPO / 'frontend' / 'ferp'))
PREFIX = (os.environ.get('FERP_PREFIX', '/ferp') or '').rstrip('/')
LANGS = ['ar', 'en', 'fr', 'tr']
WA = 'https://wa.me/2010299927423'

SEARCH_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
              'stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/>'
              '<path d="M20 20l-3.6-3.6"/></svg>')

CSS = '''
/* ---------- v6: بحث + ديمو ---------- */
.search-open{width:36px;height:36px;flex:0 0 auto;display:grid;place-items:center;border-radius:9px;border:1px solid var(--line);background:var(--bg);color:var(--ink2);cursor:pointer;padding:0}
.search-open svg{width:16px;height:16px}
.search-open:hover{border-color:var(--accent-line);color:var(--accent)}
.nav-demo{flex:0 0 auto;width:auto!important}
.sbox{position:fixed;inset:0;background:rgba(12,14,22,.55);z-index:90;display:flex;align-items:flex-start;justify-content:center;padding:8vh 16px 16px}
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
@media(max-width:560px){
  .search-open{width:30px;height:30px}.search-open svg{width:14px;height:14px}
  .sbox{padding:4vh 10px 10px}
}

/* ---------- v6 mobile fix ---------- */
@media(max-width:560px){
  .nav{flex-wrap:wrap;row-gap:6px;height:auto;padding:7px 0}
  .brand{flex-shrink:1;min-width:0}
  .nav-cta{flex-shrink:1;min-width:0;flex-wrap:wrap;row-gap:6px;justify-content:flex-end}
  .nav-ask{display:none!important}
  .nav-cta .btn-primary{display:none!important}
  .nav-cta .btn-ghost{padding:6px 9px;font-size:11.5px}
  .nav-cta{gap:6px}
  .nav{flex-wrap:nowrap;gap:6px}
  .brand img{height:26px}
  .lang-sw{gap:2px}
  .lang-sw a{padding:3px 5px;font-size:9.5px;border-radius:6px}
  .theme-toggle{width:30px;height:30px}
  .nav-demo{width:auto!important;padding:7px 9px;font-size:11.5px;white-space:nowrap}
}
@media(max-width:400px){
  .brand .sub{display:none}
  .lang-sw a{padding:3px 4px;font-size:9px}
  .nav-demo{width:auto!important;padding:6px 8px;font-size:11px}
}@media(max-width:430px){
  .stats{display:grid;grid-template-columns:1fr 1fr;gap:10px 14px;border-top:0;padding-top:0}
  .stat{border:0;padding:0;margin:0}
  .stat b{font-size:20px}
  h1{font-size:24px}
  .lead{font-size:13.5px}
  .wrap{padding:0 14px}
}@media(max-width:380px){
  .wrap{padding:0 11px}
  .lang-sw a{padding:2px 4px;font-size:8.5px}
  .nav-demo{width:auto!important;padding:5px 7px;font-size:10.5px}
  .theme-toggle,.search-open{width:27px;height:27px}
  .search-open svg{width:13px;height:13px}
  h1{font-size:22px}
  .stat b{font-size:18px}
}@media(max-width:380px){
  .nav-cta{gap:4px}
  .nav{gap:4px}
  .brand img{height:22px}
  .nav-demo{width:auto!important;padding:5px 6px;font-size:10px}
  .lang-sw{gap:1px}
}@media(max-width:430px){
  .vrow .go{display:none}
  .vrow .meta{min-width:0}
  .vrow h4{overflow-wrap:anywhere}
  .vrow{gap:10px;padding:8px}
}@media(max-width:430px){
  .nav{flex-wrap:wrap;row-gap:8px}
  .brand{order:1}
  .nav-cta{order:2;flex:1 1 auto;justify-content:flex-end;flex-wrap:nowrap}
  .nav-demo{order:3;width:100%!important;justify-content:center;padding:9px 10px;font-size:12.5px}
}@media(max-width:430px){
  .crumbs .in{flex-wrap:wrap;row-gap:4px;font-size:11.5px}
}
'''

JS = r'''
/* ---------- v6: بحث + ديمو ---------- */
(function(){
  var D=document, R=D.documentElement;
  var T=window.FERP_V6||{};
  // ---- بحث ----
  var btn=D.querySelector('.search-open'), box=D.getElementById('sbox'),
      inp=D.getElementById('sq'), out=D.getElementById('sout');
  function norm(s){
    s=(s||'').toString().toLowerCase();
    s=s.replace(/[\u064B-\u0652\u0670\u0640]/g,'');
    s=s.replace(/[\u0623\u0625\u0622]/g,'\u0627').replace(/\u0649/g,'\u064a').replace(/\u0629/g,'\u0647');
    s=s.replace(/[\u060C\u061B\u061F\u066A-\u066D]/g,' ');
    return s.replace(/\s+/g,' ').trim();
  }
  var DATA=(window.FERP_SEARCH||[]).map(function(e){
    return {t:e.t, d:e.d||'', u:e.u, k:e.k, nt:norm(e.t), nd:norm(e.t+' '+(e.d||''))};
  });
  function esc(s){return (s||'').replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function run(q){
    if(!out) return;
    var nq=norm(q);
    if(nq.length<2){ out.innerHTML=''; return; }
    var toks=nq.split(' ');
    var hits=[];
    for(var i=0;i<DATA.length;i++){
      var e=DATA[i], ok=true, score=0;
      for(var j=0;j<toks.length;j++){
        var tk=toks[j];
        if(e.nt.indexOf(tk)>=0) score+=3;
        else if(e.nd.indexOf(tk)>=0) score+=1;
        else { ok=false; break; }
      }
      if(ok) hits.push([score,e]);
    }
    hits.sort(function(a,b){return b[0]-a[0];});
    if(!hits.length){ out.innerHTML='<div class="sbox-empty">'+esc(T.none||'')+'</div>'; return; }
    var h='';
    for(var k=0;k<hits.length && k<20;k++){
      var e=hits[k][1], lab=(e.k==='faq')?(T.faq||'FAQ'):(T.video||'Video');
      h+='<a class="sres" href="'+e.u+'"><b><i>'+esc(lab)+'</i>'+esc(e.t)+'</b><span>'+esc((e.d||'').slice(0,150))+'</span></a>';
    }
    out.innerHTML=h;
  }
  function openBox(){
    if(!box) return;
    box.hidden=false;
    if(inp){ inp.value=''; inp.focus(); }
    if(out) out.innerHTML='';
  }
  function closeBox(){ if(box) box.hidden=true; }
  if(btn) btn.addEventListener('click', openBox);
  if(box){
    box.addEventListener('click', function(ev){ if(ev.target===box) closeBox(); });
    var x=box.querySelector('.sbox-x'); if(x) x.addEventListener('click', closeBox);
    D.addEventListener('keydown', function(ev){
      if(ev.key==='Escape') closeBox();
      if((ev.key==='/'||((ev.ctrlKey||ev.metaKey)&&ev.key==='k')) && box.hidden){ ev.preventDefault(); openBox(); }
    });
    if(inp) inp.addEventListener('input', function(){ run(inp.value); });
  }
  // ---- ديمو ----
  var forms=D.querySelectorAll('.demo-form');
  for(var f=0; f<forms.length; f++){
    (function(form){
      form.addEventListener('submit', function(ev){
        ev.preventDefault();
        var name=(form.querySelector('input[name=name]')||{}).value||'';
        var city=(form.querySelector('input[name=city]')||{}).value||'';
        var msg=(form.getAttribute('data-msg')||'').replace('{name}', name.trim()).replace('{city}', city.trim());
        var url=(form.getAttribute('data-wa')||'')+'?text='+encodeURIComponent(msg);
        window.open(url, '_blank', 'noopener');
      });
    })(forms[f]);
  }
})();
'''

MARK = '<!-- v6 -->'


def block_demo(T):
    return f'''{MARK}<section class="demo-sec" id="demo"><div class="wrap">
  <div class="demo-card">
    <div class="demo-txt"><h2>{T['demo_title']}</h2><p>{T['demo_sub']}</p></div>
    <form class="demo-form" data-wa="{WA}" data-msg="{T['demo_msg']}">
      <label><span>{T['demo_name']}</span><input name="name" type="text" autocomplete="organization" required maxlength="80"></label>
      <label><span>{T['demo_city']}</span><input name="city" type="text" autocomplete="address-level2" required maxlength="60"></label>
      <button class="btn btn-primary" type="submit">{T['demo_send']}</button>
      <p class="demo-note">{T['demo_note']}</p>
    </form>
  </div>
</div></section>
<div class="sbox" id="sbox" hidden><div class="sbox-in" role="dialog" aria-modal="true" aria-label="{T['search_title']}">
  <div class="sbox-bar"><input id="sq" type="search" placeholder="{T['search_ph']}" aria-label="{T['search_ph']}" autocomplete="off">
    <button class="sbox-x" type="button" aria-label="{T['search_close']}">×</button></div>
  <div class="sbox-out" id="sout"></div>
</div></div>
<script>window.FERP_V6={{video:{T['search_video']!r},faq:{T['search_faq']!r},none:{T['search_none']!r}}};</script>
'''


def patch_page(path, lang, T):
    html = path.read_text(encoding='utf-8')
    if MARK in html:
        return False
    changed = False
    # 1) زرار البحث في الهيدر
    if 'search-open' not in html:
        needle = '<div class="nav-cta">'
        if needle in html:
            html = html.replace(needle, needle + f'<button class="search-open" type="button" aria-label="{T["search_btn"]}" title="{T["search_btn"]}">{SEARCH_SVG}</button>', 1)
            changed = True
    # 2) زرار الديمو في الهيدر
    if 'nav-demo' not in html:
        needle = '</div></header>'
        if needle in html:
            html = html.replace(needle, f'<a class="btn btn-primary btn-sm nav-demo" href="#demo">{T["demo_btn"]}</a>' + needle, 1)
            changed = True
    # 3) بلوك الديمو + صندوق البحث قبل الفوتر
    if '<footer>' in html:
        html = html.replace('<footer>', block_demo(T) + '<footer>', 1)
        changed = True
    # 4) سكربت البحث
    m = re.search(r'<script src="([^"]*assets/site\.js)"', html)
    if m and 'assets/search.js' not in html:
        base = m.group(1).rsplit('/', 1)[0]
        html = html.replace(m.group(0), f'<script src="{base}/search.js" defer></script>' + m.group(0), 1)
        changed = True
    if changed:
        path.write_text(html, encoding='utf-8')
    return changed


def main():
    total = 0
    for lang in LANGS:
        T = C[lang]
        css = ROOT / lang / 'assets' / 'style.css'
        if css.exists():
            c = css.read_text(encoding='utf-8')
            if 'v6: بحث + ديمو' not in c:
                css.write_text(c + CSS, encoding='utf-8')
        js = ROOT / lang / 'assets' / 'site.js'
        if js.exists():
            j = js.read_text(encoding='utf-8')
            if 'v6: بحث + ديمو' not in j:
                js.write_text(j + JS, encoding='utf-8')
        n = 0
        for f in (ROOT / lang).rglob('index.html'):
            if patch_page(f, lang, T):
                n += 1
        print(lang, 'pages patched', n)
        total += n
    print('total', total)


if __name__ == '__main__':
    main()
