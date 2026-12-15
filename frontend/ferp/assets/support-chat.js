/* شات مساعد فيرب المدمج في صفحة الدعم (نفس API الموقع) */
(function () {
  "use strict";
  var form = document.getElementById("sup-form");
  if (!form) return;
  var input = document.getElementById("sup-q");
  var msgs = document.getElementById("sup-msgs");
  var send = form.querySelector(".send");
  var convId = sessionStorage.getItem("ferp_conv") || null;
  var busy = false;

  function esc(s) { return s.replace(/[&<>"']/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]; }); }
  function linkify(t) {
    var re = /\[([^\]]{1,80})\]\(((?:https?:\/\/|tel:|mailto:)[^\s)]+)\)|((?:https?:\/\/|tel:|mailto:)[^\s<]+)/g;
    return esc(t).replace(re, function (m, label, url1, url2) {
      var u = url1 || url2;
      var text = label || u.replace(/^https?:\/\//, "").replace(/^tel:/, "").replace(/^mailto:/, "");
      return '<a href="' + u + '" target="_blank" rel="noopener" style="color:var(--accent-ink,#c25a05);font-weight:700">' + text.slice(0, 60) + '</a>';
    });
  }
  function add(role, html) {
    var d = document.createElement("div");
    d.className = "bub " + (role === "me" ? "me" : "bot");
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
    var typing = add("bot", "بيكتب…");
    fetch("/api/chat", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, conversation_id: convId, channel: "web" })
    }).then(function (r) { if (!r.ok) throw new Error("http " + r.status); return r.json(); })
      .then(function (d) {
        typing.remove();
        convId = d.conversation_id || convId;
        if (convId) sessionStorage.setItem("ferp_conv", convId);
        var html = linkify(d.reply || "");
        var vids = (d.sources || []).filter(function (s) { return s && s.url && (s.layer === "video" || s.kind === "video" || s.type === "video"); }).slice(0, 3);
        if (vids.length) {
          html += '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">' + vids.map(function (v) {
            return '<a href="' + v.url + '" target="_blank" rel="noopener" style="background:var(--accent-soft,#fff7ef);border:1px solid var(--accent-line,#f6dcc0);' +
              'color:#8a4b10;border-radius:7px;padding:6px 9px;font-size:11px;font-weight:700;text-decoration:none">▶ ' +
              esc(v.title || "فيديو الشرح") + "</a>";
          }).join("") + "</div>";
        }
        add("bot", html);
      })
      .catch(function () { typing.remove(); add("bot", "معلش، حصلت مشكلة في الاتصال. جرّب تاني أو استخدم بيانات التواصل اللي جنب."); })
      .then(function () { busy = false; send.disabled = false; input.focus(); });
  });
})();
