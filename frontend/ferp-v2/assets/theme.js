/* تبديل الوضع الليلي/النهاري - يحفظ اختيار الزائر في localStorage */
(function () {
  "use strict";
  var KEY = "ferp-theme", root = document.documentElement;
  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function paint(t) {
    if (t === "dark") root.setAttribute("data-theme", "dark");
    else root.removeAttribute("data-theme");
    var b = document.querySelector(".theme-toggle");
    if (b) {
      b.setAttribute("aria-pressed", t === "dark" ? "true" : "false");
      b.setAttribute("title", t === "dark" ? "الوضع النهاري" : "الوضع الليلي");
      b.setAttribute("aria-label", t === "dark" ? "التبديل إلى الوضع النهاري" : "التبديل إلى الوضع الليلي");
    }
  }
  if (stored() === "dark") root.setAttribute("data-theme", "dark");
  function init() {
    var b = document.querySelector(".theme-toggle");
    if (!b) return;
    paint(root.getAttribute("data-theme") === "dark" ? "dark" : "light");
    b.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      paint(next); save(next);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
