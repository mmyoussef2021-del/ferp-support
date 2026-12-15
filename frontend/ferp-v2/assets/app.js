/* فيديوهات فيرب — بحث وفلترة بدون مكتبات */
(function () {
  "use strict";
  var dataEl = document.getElementById("vdata");
  if (dataEl) {
    var items = JSON.parse(dataEl.textContent);
    var list = document.getElementById("vlist");
    var q = document.getElementById("vq");
    var count = document.getElementById("vcount");
    var empty = document.getElementById("vempty");
    var chips = [].slice.call(document.querySelectorAll("[data-sec]"));
    var sec = "";

    function render() {
      var term = (q && q.value || "").trim().toLowerCase();
      var out = items.filter(function (v) {
        if (sec && v.section !== sec) return false;
        if (!term) return true;
        return (v.title + " " + v.section + " " + v.keywords.join(" ")).toLowerCase().indexOf(term) > -1;
      });
      list.innerHTML = out.map(function (v) {
        return '<a class="vrow" href="' + v.href + '"><div class="th"><img src="' + v.thumb + '" alt="" loading="lazy" width="176" height="99">' +
          '<div class="play"><span>▶</span></div></div><div class="meta"><h4>' + v.title + '</h4>' +
          '<div class="tag">' + v.section + ' · فيديو ' + v.num + '</div></div><span class="go">شاهد ←</span></a>';
      }).join("");
      if (count) count.textContent = out.length;
      if (empty) empty.hidden = out.length > 0;
    }
    if (q) q.addEventListener("input", render);
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        chips.forEach(function (x) { x.classList.remove("on"); });
        c.classList.add("on");
        sec = c.getAttribute("data-sec") || "";
        render();
      });
    });
    render();
  }

  var cover = document.querySelector(".player .cover");
  if (cover) {
    cover.addEventListener("click", function () {
      var id = cover.getAttribute("data-id");
      var f = document.createElement("iframe");
      f.src = "https://drive.google.com/file/d/" + id + "/preview";
      f.allow = "autoplay; fullscreen";
      f.setAttribute("allowfullscreen", "");
      f.setAttribute("title", "فيديو شرح فيرب");
      cover.parentNode.appendChild(f);
      cover.remove();
    });
  }
})();
