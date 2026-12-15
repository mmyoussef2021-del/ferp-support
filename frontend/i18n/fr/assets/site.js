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
    function render() {
      var term = (q && q.value || "").trim().toLowerCase();
      var out = items.filter(function (v) {
        if (sec && v.section !== sec) return false;
        if (!term) return true;
        return (v.title + " " + v.section + " " + (v.keywords || []).join(" ")).toLowerCase().indexOf(term) > -1;
      });
      list.innerHTML = out.map(function (v) {
        return '<a class="vrow" href="' + v.href + '"><div class="th"><img src="' + v.thumb + '" alt="" loading="lazy" width="176" height="99">' +
          '<div class="play"><span>▶</span></div></div><div class="meta"><h4>' + esc(v.title) + '</h4>' +
          '<div class="tag">' + esc(v.seclabel || v.section) + " · " + esc(L.video || "video") + " " + esc(v.num) + '</div></div><span class="go">' + esc(L.watch || "Watch") + "</span></a>";
      }).join("");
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
    var id = cover.getAttribute("data-id"), f = document.createElement("iframe");
    f.src = "https://drive.google.com/file/d/" + id + "/preview";
    f.allow = "autoplay; fullscreen"; f.setAttribute("allowfullscreen", "");
    f.setAttribute("title", L.video_player_title || "FERP video");
    cover.parentNode.appendChild(f); cover.remove();
  });

  var KB = null;
  function loadKB(cb) {
    if (KB) return cb(KB);
    fetch("assets/kb.json").then(function (r) { return r.json(); }).then(function (d) { KB = d; cb(d); })
      .catch(function () { cb({ faq: [], email: "ferp@ultimate-eg.net", phone: "+20 102 992 7423", wa: "https://wa.me/201029927423", tawk: "https://tawk.to/chat/6061c9a5067c2605c0bd4bcf/1f1uvncno" }); });
  }
  function answer(kb, text) {
    var words = text.toLowerCase().replace(/[؟?.,!،]/g, " ").split(/\s+/).filter(function (w) { return w.length > 2; });
    var best = null, bs = 0;
    (kb.faq || []).forEach(function (p) {
      var hay = (p[0] + " " + p[1]).toLowerCase(), sc = 0;
      words.forEach(function (w) { if (hay.indexOf(w) > -1) sc++; });
      if (sc > bs) { bs = sc; best = p; }
    });
    return (best && bs >= 2) ? best[1] : (L.assistant_fallback || "");
  }
  function contacts(kb) {
    return '<div class="fc-chips"><a class="fc-chip" href="' + (kb.wa || "https://wa.me/201029927423") + '" target="_blank" rel="noopener">WhatsApp</a>' +
      '<a class="fc-chip" href="' + kb.tawk + '" target="_blank" rel="noopener">' + esc(L.assistant_chat || "Support chat") + "</a>" +
      '<a class="fc-chip" href="mailto:' + kb.email + '">' + esc(kb.email) + "</a>" +
      '<a class="fc-chip" href="tel:+201029927423">' + esc(kb.phone) + "</a></div>";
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
    loadKB(function (kb) { setTimeout(function () { typing.remove(); add("bot", esc(answer(kb, text)) + contacts(kb)); }, 300); });
  });

  var sform = document.getElementById("sup-form");
  if (sform) {
    var sin = document.getElementById("sup-q"), smsgs = document.getElementById("sup-msgs");
    sform.addEventListener("submit", function (e) {
      e.preventDefault();
      var t = sin.value.trim(); if (!t) return;
      var me = document.createElement("div"); me.className = "bub me"; me.textContent = t; smsgs.appendChild(me); sin.value = "";
      loadKB(function (kb) {
        var b = document.createElement("div"); b.className = "bub bot"; b.textContent = answer(kb, t); smsgs.appendChild(b);
        var lk = document.createElement("div"); lk.className = "bub bot"; lk.innerHTML = contacts(kb); smsgs.appendChild(lk);
        smsgs.scrollTop = smsgs.scrollHeight;
      });
    });
  }
})();
