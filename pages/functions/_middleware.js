export async function onRequest(context) {
  const url = new URL(context.request.url);
  const p = url.pathname;
  const R = (to) => Response.redirect(url.origin + to, 301);
  if (p === "/ferp" || p === "/ferp/") return R("/ferp/ar/");
  if (p === "/ferp-v2" || p.startsWith("/ferp-v2/")) {
    const rest = p.slice("/ferp-v2".length).replace(/^\/+/, "");
    return R("/ferp/ar/" + rest);
  }
  if (p.startsWith("/ferp/")) {
    const seg = p.slice("/ferp/".length).split("/")[0];
    if (!["ar", "en", "fr", "tr"].includes(seg)) return R("/ferp/ar/" + p.slice("/ferp/".length));
  }
  return context.next();
}
