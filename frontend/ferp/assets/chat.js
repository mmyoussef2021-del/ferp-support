/* مساعد فيرب — زر دائري عائم + بانل صغير (بدون مكتبات) */
(function () {
  "use strict";
  if (window.__ferpChat) return;
  window.__ferpChat = true;

  var API = "";
  var css =
    ".fc-fab{position:fixed;left:22px;bottom:22px;z-index:900;width:56px;height:56px;border-radius:50%;border:0;cursor:pointer;" +
    "background:#f38121;color:#fff;display:grid;place-items:center;box-shadow:0 14px 30px rgba(243,129,33,.42);font-family:inherit}" +
    ".fc-fab:hover{transform:translateY(-2px)}.fc-fab svg{width:24px;height:24px}" +
    ".fc-fab .fc-dot{position:absolute;top:2px;right:2px;width:12px;height:12px;border-radius:50%;background:#22a06b;border:2px solid #fff}" +
    ".fc-panel{position:fixed;left:22px;bottom:90px;z-index:901;width:380px;height:560px;max-height:calc(100vh - 120px);background:var(--bg,#fff);border:1px solid var(--line,#e6e8ee);" +
    "border-radius:16px;box-shadow:0 30px 70px -24px rgba(18,19,26,.45);display:none;flex-direction:column;overflow:hidden;" +
    "font-family:'Segoe UI',Tahoma,Arial,sans-serif;direction:rtl}" +
    ".fc-panel[data-open='1']{display:flex}" +
    ".fc-head{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--line2,#eef0f4);background:var(--soft,#fbfcfd)}" +
    ".fc-av{width:32px;height:32px;border-radius:9px;background:#f38121;color:#fff;display:grid;place-items:center;font-weight:900;font-size:13px}" +
    ".fc-head b{font-size:13.5px;color:var(--ink,#12131a)}.fc-head small{display:block;font-size:10.5px;color:#22a06b;font-weight:700}" +
    ".fc-x{margin-right:auto;width:28px;height:28px;border-radius:8px;border:1px solid var(--line,#e6e8ee);background:var(--bg,#fff);color:var(--ink2,#6b7180);cursor:pointer;font-size:15px;line-height:1}" +
    ".fc-msgs{flex:1;overflow-y:auto;padding:14px;display:grid;gap:10px;align-content:start;background:var(--bg,#fff)}" +
    ".fc-bub{max-width:92%;font-size:12.8px;line-height:1.85;padding:10px 12px;border-radius:11px;white-space:pre-wrap;word-break:break-word}" +
    ".fc-me{justify-self:start;background:var(--bg3,#f1f3f7);color:var(--ink,#12131a)}" +
    ".fc-bot{justify-self:end;background:var(--bg,#fff);border:1px solid var(--line,#e6e8ee);color:var(--ink,#12131a)}" +
    ".fc-bot a{color:var(--accent-ink,#c25a05);font-weight:700;text-decoration:underline}" +
    ".fc-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}" +
    ".fc-chip{display:inline-flex;align-items:center;gap:6px;background:var(--bg,#fff)7ef;border:1px solid var(--accent-line,#f6dcc0);color:var(--accent-ink,#8a4b10);border-radius:7px;" +
    "padding:6px 9px;font-size:11px;font-weight:700;text-decoration:none}" +
    ".fc-inp{display:flex;align-items:center;gap:8px;padding:10px 12px;border-top:1px solid var(--line2,#eef0f4);background:var(--soft,#fbfcfd)}" +
    ".fc-inp input{flex:1;border:1px solid var(--line,#e6e8ee);border-radius:8px;padding:10px 11px;font-size:12.5px;font-family:inherit;background:var(--bg,#fff);color:var(--ink,#12131a);outline:none}" +
    ".fc-inp input:focus{border-color:#f38121}" +
    ".fc-send{width:36px;height:36px;border-radius:9px;border:0;background:#f38121;color:#fff;cursor:pointer;display:grid;place-items:center}" +
    ".fc-send[disabled]{opacity:.55;cursor:default}" +
    ".fc-typing{font-size:11.5px;color:var(--faint,#8f96a6)}" +
    "@media(max-width:520px){.fc-fab{left:16px;bottom:16px;width:52px;height:52px}" +
    ".fc-panel{left:0;right:0;bottom:0;width:auto;height:74vh;max-height:none;border-radius:16px 16px 0 0}.fc-panel~.fc-fab{display:none}" +
    ".fc-open .fc-fab{display:none}}";

  var st = document.createElement("style");
  st.textContent = css;
  document.head.appendChild(st);

  var fab = document.createElement("button");
  fab.className = "fc-fab";
  fab.setAttribute("aria-label", "مساعد فيرب");
  fab.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 9 9 0 0 1-3.9-.9L3 21l1.9-5.1a8.3 8.3 0 0 1-.9-3.9A8.4 8.4 0 0 1 12.5 3 8.4 8.4 0 0 1 21 11.5z"/></svg><span class="fc-dot"></span>';

  var panel = document.createElement("div");
  panel.className = "fc-panel";
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-label", "مساعد فيرب");
  panel.innerHTML =
    '<div class="fc-head"><span class="fc-av">◍</span><div><b>مساعد فيرب</b><small>متصل</small></div>' +
    '<button class="fc-x" aria-label="إغلاق">×</button></div>' +
    '<div class="fc-msgs"><div class="fc-bub fc-bot">أهلًا، أنا مساعد فيرب. اسأل عن أي حاجة في النظام — نقاط البيع، المخزون، الحسابات، الموارد البشرية — وأقدر أرشّحلك الفيديو اللي يشرحها.</div></div>' +
    '<form class="fc-inp"><input type="text" placeholder="اكتب سؤالك عن فيرب…" aria-label="سؤالك"><button class="fc-send" type="submit" aria-label="إرسال">' +
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M2 21l21-9L2 3v7l15 2-15 2z"/></svg></button></form>';

  document.body.appendChild(fab);
  document.body.appendChild(panel);

  var msgs = panel.querySelector(".fc-msgs");
  var form = panel.querySelector("form");
  var input = panel.querySelector("input");
  var send = panel.querySelector(".fc-send");
  var convId = sessionStorage.getItem("ferp_conv") || null;
  var busy = false;

  function open() { panel.setAttribute("data-open", "1"); document.documentElement.classList.add("fc-open"); input.focus(); }
  function close() { panel.removeAttribute("data-open"); document.documentElement.classList.remove("fc-open"); fab.focus(); }
  fab.addEventListener("click", function () { panel.getAttribute("data-open") === "1" ? close() : open(); });
  panel.querySelector(".fc-x").addEventListener("click", close);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });

  function esc(s) { return s.replace(/[&<>"']/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]; }); }
  function linkify(t) {
    var re = /\[([^\]]{1,80})\]\(((?:https?:\/\/|tel:|mailto:)[^\s)]+)\)|((?:https?:\/\/|tel:|mailto:)[^\s<]+)/g;
    return esc(t).replace(re, function (m, label, url1, url2) {
      var u = url1 || url2;
      var text = label || u.replace(/^https?:\/\//, "").replace(/^tel:/, "").replace(/^mailto:/, "");
      return '<a href="' + u + '" target="_blank" rel="noopener">' + text.slice(0, 60) + '</a>';
    });
  }
  function add(role, html) {
    var d = document.createElement("div");
    d.className = "fc-bub " + (role === "me" ? "fc-me" : "fc-bot");
    d.innerHTML = html;
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
    return d;
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var text = input.value.trim();
    if (!text || busy) return;
    busy = true; send.disabled = true;
    add("me", esc(text));
    input.value = "";
    var typing = add("bot", '<span class="fc-typing">بيكتب…</span>');
    fetch(API + "/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, conversation_id: convId, channel: "web" })
    }).then(function (r) { if (!r.ok) throw new Error("http " + r.status); return r.json(); })
      .then(function (d) {
        typing.remove();
        convId = d.conversation_id || convId;
        if (convId) sessionStorage.setItem("ferp_conv", convId);
        var html = linkify(d.reply || "");
        var vids = (d.sources || []).filter(function (s) { return s && s.url && (s.layer === "video" || s.kind === "video" || s.type === "video"); }).slice(0, 3);
        if (vids.length) {
          html += '<div class="fc-chips">' + vids.map(function (v) {
            return '<a class="fc-chip" href="' + v.url + '" target="_blank" rel="noopener">▶ ' + esc(v.title || "فيديو الشرح") + '</a>';
          }).join("") + "</div>";
        }
        add("bot", html);
      })
      .catch(function () { typing.remove(); add("bot", "معلش، حصلت مشكلة في الاتصال. جرّب تاني أو استخدم بيانات التواصل في صفحة الدعم."); })
      .then(function () { busy = false; send.disabled = false; input.focus(); });
  });
})();
