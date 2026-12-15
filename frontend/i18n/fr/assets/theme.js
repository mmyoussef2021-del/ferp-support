(function(){var K="ferp-theme",r=document.documentElement;
function g(){try{return localStorage.getItem(K)}catch(e){return null}}
function s(v){try{localStorage.setItem(K,v)}catch(e){}}
function p(t){if(t==="dark")r.setAttribute("data-theme","dark");else r.removeAttribute("data-theme");
var b=document.querySelector(".theme-toggle");if(b){b.setAttribute("aria-pressed",t==="dark"?"true":"false");
var d=b.getAttribute("data-dark")||"Dark mode",l=b.getAttribute("data-light")||"Light mode";
b.setAttribute("title",t==="dark"?l:d);b.setAttribute("aria-label",t==="dark"?l:d);}}
if(g()==="dark")r.setAttribute("data-theme","dark");
function i(){var b=document.querySelector(".theme-toggle");if(!b)return;
p(r.getAttribute("data-theme")==="dark"?"dark":"light");
b.addEventListener("click",function(){var n=r.getAttribute("data-theme")==="dark"?"light":"dark";p(n);s(n);});}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",i);else i();})();