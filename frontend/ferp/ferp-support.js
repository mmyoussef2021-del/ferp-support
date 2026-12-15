/*!
 * مساعد دعم فيرب — زرار عائم جاهز للصق في أي صفحة.
 *
 * طريقة الاستخدام (سطر واحد قبل </body>):
 *   <script src="https://YOUR-HOST/ferp-support.js" data-support-url="https://YOUR-SUPPORT-PAGE/" defer></script>
 *
 * الخصائص الاختيارية:
 *   data-support-url   رابط صفحة المساعد (نسخة تجريبية أو السيرفر) — افتراضي: /support/
 *   data-label         نص الزرار — افتراضي: «مساعد فيرب»
 *   data-side          right | left — افتراضي: left (بيتناسب مع RTL)
 *   data-color         لون الزرار — افتراضي: #F38121
 *   data-open          "1" لفتح المساعد تلقائيًا بعد التحميل
 */
(function () {
  "use strict";
  if (window.__ferpSupportLoaded) return;
  window.__ferpSupportLoaded = true;

  var script = document.currentScript || (function () {
    var all = document.getElementsByTagName("script");
    return all[all.length - 1];
  })();

  var cfg = {
    url: (script && script.getAttribute("data-support-url")) || "/support/",
    label: (script && script.getAttribute("data-label")) || "مساعد فيرب",
    side: (script && script.getAttribute("data-side")) || "left",
    color: (script && script.getAttribute("data-color")) || "#F38121",
    open: script && script.getAttribute("data-open") === "1",
  };

  var css =
    ".ferp-fab{position:fixed;bottom:22px;z-index:2147483000;display:inline-flex;align-items:center;gap:9px;" +
    "padding:13px 18px;border:0;border-radius:999px;cursor:pointer;font-family:'Segoe UI',Tahoma,Arial,sans-serif;" +
    "font-size:15px;font-weight:700;color:#fff;background:linear-gradient(180deg,#f89440,var(--ferp-color,#F38121));" +
    "box-shadow:0 10px 26px rgba(243,129,33,.38);transition:transform .16s ease,box-shadow .16s ease}" +
    ".ferp-fab:hover{transform:translateY(-2px);box-shadow:0 14px 32px rgba(243,129,33,.45)}" +
    ".ferp-fab svg{flex:0 0 auto}" +
    ".ferp-fab--left{left:22px}.ferp-fab--right{right:22px}" +
    ".ferp-shell{position:fixed;top:0;left:0;width:100%;height:100%;z-index:2147483001;display:none;background:rgba(16,21,42,.42);" +
    "backdrop-filter:blur(2px);align-items:flex-end;justify-content:center}" +
    ".ferp-shell[data-open='1']{display:flex}" +
    ".ferp-frame-wrap{position:relative;width:100%;max-width:430px;height:min(88vh,780px);margin:0 auto;" +
    "background:#fff;border-radius:22px 22px 0 0;overflow:hidden;box-shadow:0 -14px 44px rgba(16,21,42,.3);" +
    "display:flex;flex-direction:column}" +
    ".ferp-frame{flex:1;width:100%;border:0;display:block}" +
    ".ferp-close{position:absolute;top:10px;left:10px;z-index:2;width:34px;height:34px;border:0;border-radius:11px;" +
    "background:rgba(255,255,255,.92);color:#46506b;font-size:20px;line-height:1;cursor:pointer;" +
    "box-shadow:0 2px 10px rgba(16,21,42,.18)}" +
    "@media(min-width:720px){.ferp-shell{align-items:center}" +
    ".ferp-frame-wrap{border-radius:22px;height:min(80vh,760px);box-shadow:0 24px 60px rgba(16,21,42,.3)}" +
    ".ferp-fab--left{left:26px}.ferp-fab--right{right:26px}}";

  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  var fab = document.createElement("button");
  fab.className = "ferp-fab ferp-fab--" + (cfg.side === "right" ? "right" : "left");
  fab.style.setProperty("--ferp-color", cfg.color);
  fab.setAttribute("aria-label", cfg.label);
  fab.innerHTML =
    '<svg width="20" height="20" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="13" fill="#fff" opacity=".18"/>' +
    '<g fill="#fff"><circle cx="15" cy="14" r="3.3"/><circle cx="24" cy="14" r="3.3"/><circle cx="33" cy="14" r="3.3"/>' +
    '<circle cx="15" cy="24" r="3.3"/><circle cx="24" cy="24" r="3.3"/><circle cx="15" cy="34" r="3.3"/></g></svg>' +
    "<span>" + cfg.label + "</span>";

  var shell = document.createElement("div");
  shell.className = "ferp-shell";
  shell.innerHTML =
    '<div class="ferp-frame-wrap"><button class="ferp-close" aria-label="إغلاق">×</button>' +
    '<iframe class="ferp-frame" title="' + cfg.label + '" loading="lazy" allow="clipboard-write"></iframe></div>';

  // بعض الصفحات بتطلع أعرض من شاشة الموبايل، فبنثبّت اللوحة على الـvisual viewport
  function fitToViewport() {
    var vv = window.visualViewport;
    var ox = window.scrollX || 0;      // لو الصفحة نفسها فيها سكرول أفقي
    var oy = window.scrollY || 0;
    var w = vv ? vv.width : window.innerWidth;
    var h = vv ? vv.height : window.innerHeight;
    shell.style.left = -ox + "px";
    shell.style.top = -oy + "px";
    shell.style.width = w + "px";
    shell.style.height = h + "px";
  }

  function openPanel() {
    var frame = shell.querySelector(".ferp-frame");
    if (!frame.getAttribute("src")) frame.setAttribute("src", cfg.url);
    fitToViewport();
    shell.setAttribute("data-open", "1");
  }

  if (window.visualViewport) {
    window.visualViewport.addEventListener("resize", fitToViewport);
    window.visualViewport.addEventListener("scroll", fitToViewport);
  }
  window.addEventListener("resize", fitToViewport);
  function closePanel() {
    shell.setAttribute("data-open", "0");
  }

  fab.addEventListener("click", openPanel);
  shell.querySelector(".ferp-close").addEventListener("click", closePanel);
  shell.addEventListener("click", function (e) {
    if (e.target === shell) closePanel();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closePanel();
  });

  function mount() {
    document.body.appendChild(fab);
    document.body.appendChild(shell);
    if (cfg.open) openPanel();
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
