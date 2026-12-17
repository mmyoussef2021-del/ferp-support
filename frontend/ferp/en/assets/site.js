/* FERP multilingual site: video search, player cover, assistant (local KB) */
(function () {
  "use strict";
  var L = window.L10N || {}, DIR = L.dir || "rtl";
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]; }); }

  var dataEl = document.getElementById("vdata");
  if (dataEl) {
    var items = JSON.parse(dataEl.textContent), list = document.getElementById("vlist"),
        q = document.getElementById("vq"), count = document.getElementById("vcount"),
        empty = document.getElementById("vempty"),
        chips = [].slice.call(document.querySelectorAll(".chips [data-sec]")), sec = "";
    var PAGE = 24, shown = PAGE, cache = [];
    var more = document.getElementById("vmore");
    function cardHtml(v) {
        return '<a class="vrow" href="' + v.href + '"><div class="th"><img src="' + v.thumb + '" alt="" loading="lazy" width="176" height="99">' +
          '<div class="play"><span>▶</span></div></div><div class="meta"><h4>' + esc(v.title) + '</h4>' +
          '<div class="tag">' + esc(v.seclabel || v.section) + (v.num ? " · " + esc(L.video || "video") + " " + esc(v.num) : "") + '</div>' +
          '<div class="vmeta"><span class="dur">' + esc(v.dur || "") + '</span><span class="lng">' + esc(v.langs || "") + '</span></div></div><span class="go">' + esc(L.watch || "Watch") + "</span></a>";
    }
    function paint() {
      list.innerHTML = cache.slice(0, shown).map(cardHtml).join("");
      if (more) more.hidden = cache.length <= shown;
    }
    if (more) more.addEventListener("click", function () { shown += PAGE; paint(); });
    function render() {
      var term = (q && q.value || "").trim().toLowerCase();
      var out = items.filter(function (v) {
        if (sec && v.section !== sec) return false;
        if (!term) return true;
        return (v.title + " " + v.section + " " + (v.keywords || []).join(" ")).toLowerCase().indexOf(term) > -1;
      });
      cache = out; shown = PAGE; paint();
      if (count) count.textContent = out.length;
      if (empty) empty.hidden = out.length > 0;
    }
    if (q) q.addEventListener("input", render);
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        chips.forEach(function (x) { x.classList.remove("on"); });
        c.classList.add("on"); sec = c.getAttribute("data-sec") || ""; render();
      });
    });
    render();
  }

  var cover = document.querySelector(".player .cover");
  if (cover) cover.addEventListener("click", function () {
    var id = cover.getAttribute("data-id"), box = cover.parentNode;
    var lang = (document.documentElement.lang || "ar").slice(0, 2);
    var TXT = {
      ar: { load: "بيحمّل من درايف…", slow: "التحميل بياخد وقت — لو مش بيفتح استخدم اللينك تحت البلير" },
      en: { load: "Loading from Drive…", slow: "Still loading — if nothing plays, use the link under the player" },
      fr: { load: "Chargement depuis Drive…", slow: "Toujours en chargement — utilisez le lien sous le lecteur" },
      tr: { load: "Drive'dan yükleniyor…", slow: "Hâlâ yükleniyor — açılmazsa oynatıcının altındaki bağlantıyı kullanın" }
    }[lang] || { load: "Loading…", slow: "" };
    var ld = document.createElement("div");
    ld.className = "player-loading";
    ld.innerHTML = '<div class="pl-box"><span class="spin"></span><b></b><small></small></div>';
    ld.querySelector("b").textContent = L.loading_drive || TXT.load;
    box.appendChild(ld);
    var f = document.createElement("iframe");
    f.src = "https://drive.google.com/file/d/" + id + "/preview";
    f.allow = "autoplay; fullscreen"; f.setAttribute("allowfullscreen", "");
    f.setAttribute("title", L.video_player_title || "FERP video");
    var frameLoaded = false;
    f.addEventListener("load", function () { frameLoaded = true; });
    box.appendChild(f);
    cover.remove();
    setTimeout(function () {
      var sm = ld.querySelector("small");
      if (!frameLoaded && sm && TXT.slow) sm.textContent = TXT.slow;
    }, 8000);
    setTimeout(function () { ld.classList.add("hide"); }, 10000);
    setTimeout(function () { if (ld.parentNode) ld.parentNode.removeChild(ld); }, 11000);
  });

  /* ---------- assistant: نفس باك-إند فيرب على ريندر (عنوان مطلق) ---------- */
  var API = "/api/chat";
  var LANG = (document.documentElement.lang || "ar").slice(0, 2);
  var convId = null;
  try { convId = sessionStorage.getItem("ferp_conv"); } catch (e) {}
  function plainText(t) {
    return String(t || "")
      .replace(/\*\*([^*]+)\*\*/g, "$1").replace(/__([^_]+)__/g, "$1")
      .replace(/`([^`]+)`/g, "$1").replace(/^#{1,6}\s*/gm, "")
      .replace(/^\s*[-*]\s+/gm, "• ").replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, "$1 $2");
  }
  function linkify(t) {
    return esc(plainText(t))
      .replace(/(https?:\/\/[^\s<]+)/g, function (u) {
        return '<a href="' + u + '" target="_blank" rel="noopener" style="color:var(--accent-ink,#c25a05);font-weight:700">' + u.replace(/^https?:\/\//, "").slice(0, 60) + "</a>";
      })
      .replace(/([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})/g, function (e2) {
        return '<a href="mailto:' + e2 + '" style="color:var(--accent-ink,#c25a05);font-weight:700">' + e2 + "</a>";
      });
  }
  function ask(text, ok, fail) {
    fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, conversation_id: convId, channel: "web", lang: LANG })
    }).then(function (r) { if (!r.ok) throw new Error("http " + r.status); return r.json(); })
      .then(function (d) {
        if (d && d.conversation_id) { convId = d.conversation_id; try { sessionStorage.setItem("ferp_conv", convId); } catch (e) {} }
        ok(d && d.reply ? d.reply : (L.assistant_fallback || ""));
      })
      .catch(function () { fail(); });
  }
  function contacts() {
    return '<div class="fc-chips">' +
      '<a class="fc-chip" href="https://wa.me/201029927423" target="_blank" rel="noopener">WhatsApp</a>' +
      '<a class="fc-chip" href="https://tawk.to/chat/6061c9a5067c2605c0bd4bcf/1f1uvncno" target="_blank" rel="noopener">' + esc(L.assistant_chat || "Support chat") + "</a>" +
      '<a class="fc-chip" href="mailto:ferp@ultimate-eg.net">ferp@ultimate-eg.net</a>' +
      '<a class="fc-chip" href="tel:+2010299927423">+20 102 992 7423</a></div>';
  }

  var css =
    ".fc-fab{position:fixed;left:22px;bottom:22px;z-index:900;width:56px;height:56px;border-radius:50%;border:0;cursor:pointer;background:#f38121;color:#fff;display:grid;place-items:center;box-shadow:0 14px 30px rgba(243,129,33,.42);font-family:inherit}" +
    ".fc-fab:hover{transform:translateY(-2px)}.fc-fab svg{width:24px;height:24px}" +
    ".fc-fab .fc-dot{position:absolute;top:2px;right:2px;width:12px;height:12px;border-radius:50%;background:#22a06b;border:2px solid #fff}" +
    ".fc-panel{position:fixed;left:22px;bottom:90px;z-index:901;width:380px;height:560px;max-height:calc(100vh - 120px);background:var(--bg,#fff);border:1px solid var(--line,#e6e8ee);border-radius:16px;box-shadow:0 30px 70px -24px rgba(18,19,26,.45);display:none;flex-direction:column;overflow:hidden;font-family:'Segoe UI',Tahoma,Arial,sans-serif;direction:" + DIR + "}" +
    ".fc-panel[data-open='1']{display:flex}" +
    ".fc-head{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--line2,#eef0f4);background:var(--soft,#fbfcfd)}" +
    ".fc-av{width:32px;height:32px;border-radius:9px;background:#f38121;color:#fff;display:grid;place-items:center;font-weight:900;font-size:13px}" +
    ".fc-head b{font-size:13.5px;color:var(--ink,#12131a)}.fc-head small{display:block;font-size:10.5px;color:#22a06b;font-weight:700}" +
    ".fc-x{margin-inline-start:auto;width:28px;height:28px;border-radius:8px;border:1px solid var(--line,#e6e8ee);background:var(--bg,#fff);color:var(--ink2,#6b7180);cursor:pointer;font-size:15px;line-height:1}" +
    ".fc-msgs{flex:1;overflow-y:auto;padding:14px;display:grid;gap:10px;align-content:start;background:var(--bg,#fff)}" +
    ".fc-bub{max-width:92%;font-size:12.8px;line-height:1.85;padding:10px 12px;border-radius:11px;white-space:pre-wrap;word-break:break-word}" +
    ".fc-me{justify-self:start;background:var(--bg3,#f1f3f7);color:var(--ink,#12131a)}" +
    ".fc-bot{justify-self:end;background:var(--bg,#fff);border:1px solid var(--line,#e6e8ee);color:var(--ink,#12131a)}" +
    ".fc-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}" +
    ".fc-chip{display:inline-flex;align-items:center;gap:6px;background:var(--bg,#fff);border:1px solid var(--accent-line,#f6dcc0);color:var(--accent-ink,#8a4b10);border-radius:7px;padding:6px 9px;font-size:11px;font-weight:700;text-decoration:none}" +
    ".fc-inp{display:flex;align-items:center;gap:8px;padding:10px 12px;border-top:1px solid var(--line2,#eef0f4);background:var(--soft,#fbfcfd)}" +
    ".fc-inp input{flex:1;border:1px solid var(--line,#e6e8ee);border-radius:8px;padding:10px 11px;font-size:12.5px;font-family:inherit;background:var(--bg,#fff);color:var(--ink,#12131a);outline:none}" +
    ".fc-inp input:focus{border-color:#f38121}" +
    ".fc-send{width:36px;height:36px;border-radius:9px;border:0;background:#f38121;color:#fff;cursor:pointer;display:grid;place-items:center}" +
    ".fc-typing{font-size:11.5px;color:var(--faint,#8f96a6)}" +
    "@media(max-width:520px){.fc-fab{left:16px;bottom:16px;width:52px;height:52px}.fc-panel{left:0;right:0;bottom:0;width:auto;height:74vh;max-height:none;border-radius:16px 16px 0 0}.fc-open .fc-fab{display:none}}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  var PH = { ar: "اكتب سؤالك عن فيرب…", en: "Type your FERP question…", fr: "Écrivez votre question sur FERP…", tr: "FERP sorunuzu yazın…" }[document.documentElement.lang] || "…";
  var fab = document.createElement("button");
  fab.className = "fc-fab"; fab.setAttribute("aria-label", L.assistant_title || "Assistant");
  fab.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 9 9 0 0 1-3.9-.9L3 21l1.9-5.1a8.3 8.3 0 0 1-.9-3.9A8.4 8.4 0 0 1 12.5 3 8.4 8.4 0 0 1 21 11.5z"/></svg><span class="fc-dot"></span>';
  var panel = document.createElement("div");
  panel.className = "fc-panel"; panel.setAttribute("role", "dialog");
  panel.innerHTML = '<div class="fc-head"><span class="fc-av">◍</span><div><b>' + esc(L.assistant_title || "Assistant") + '</b><small>' + esc(L.assistant_online || "Online") + '</small></div><button class="fc-x" aria-label="×">×</button></div>' +
    '<div class="fc-msgs"><div class="fc-bub fc-bot">' + esc(L.assistant_greet || "") + '</div></div>' +
    '<form class="fc-inp"><input type="text" placeholder="' + esc(PH) + '" aria-label="' + esc(PH) + '"><button class="fc-send" type="submit" aria-label="send"><svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M2 21l21-9L2 3v7l15 2-15 2z"/></svg></button></form>';
  document.body.appendChild(fab); document.body.appendChild(panel);
  var msgs = panel.querySelector(".fc-msgs"), form = panel.querySelector("form"), input = panel.querySelector("input");
  function add(role, html) { var d = document.createElement("div"); d.className = "fc-bub " + (role === "me" ? "fc-me" : "fc-bot"); d.innerHTML = html; msgs.appendChild(d); msgs.scrollTop = msgs.scrollHeight; return d; }
  function open() { panel.setAttribute("data-open", "1"); document.documentElement.classList.add("fc-open"); input.focus(); }
  function close() { panel.removeAttribute("data-open"); document.documentElement.classList.remove("fc-open"); fab.focus(); }
  fab.addEventListener("click", function () { panel.getAttribute("data-open") === "1" ? close() : open(); });
  panel.querySelector(".fc-x").addEventListener("click", close);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var text = input.value.trim(); if (!text) return;
    add("me", esc(text)); input.value = "";
    var typing = add("bot", '<span class="fc-typing">' + esc(L.assistant_typing || "…") + "</span>");
    ask(text, function (reply) { typing.remove(); add("bot", linkify(reply) + contacts()); },
        function () { typing.remove(); add("bot", esc(L.assistant_fallback || "") + contacts()); });
  });

  var sform = document.getElementById("sup-form");
  if (sform) {
    var sin = document.getElementById("sup-q"), smsgs = document.getElementById("sup-msgs");
    sform.addEventListener("submit", function (e) {
      e.preventDefault();
      var t = sin.value.trim(); if (!t) return;
      var me = document.createElement("div"); me.className = "bub me"; me.textContent = t; smsgs.appendChild(me); sin.value = "";
      var typing = document.createElement("div"); typing.className = "bub bot"; typing.textContent = L.assistant_typing || "…"; smsgs.appendChild(typing);
      smsgs.scrollTop = smsgs.scrollHeight;
      ask(t, function (reply) {
        typing.remove();
        var b = document.createElement("div"); b.className = "bub bot"; b.innerHTML = linkify(reply); smsgs.appendChild(b);
        var lk = document.createElement("div"); lk.className = "bub bot"; lk.innerHTML = contacts(); smsgs.appendChild(lk);
        smsgs.scrollTop = smsgs.scrollHeight;
      }, function () {
        typing.remove();
        var b = document.createElement("div"); b.className = "bub bot"; b.textContent = L.assistant_fallback || ""; smsgs.appendChild(b);
        smsgs.scrollTop = smsgs.scrollHeight;
      });
    });
  }
})();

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
