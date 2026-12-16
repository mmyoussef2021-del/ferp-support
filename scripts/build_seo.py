"""SEO tags for the FERP site: canonical, Open Graph, Twitter, JSON-LD, sitemap, robots.

The host lives in exactly one place - SITE in build_ferp_site.py - and this module
reads it from there when run from the command line. build_ferp_site.py calls
apply() at the end of a build, so generated pages carry the tags automatically.

    python3 scripts/build_seo.py [output-dir]     # default: frontend/ferp
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

START = "<!-- seo:start -->"
END = "<!-- seo:end -->"

LOCALES = {"ar": "ar_AR", "en": "en_US", "fr": "fr_FR", "tr": "tr_TR"}
LANGS = {"ar": "ar", "en": "en", "fr": "fr", "tr": "tr"}


def _text(pattern: str, raw: str, default: str = "") -> str:
    m = re.search(pattern, raw, re.I | re.S)
    return html.unescape(m.group(1)).strip() if m else default


def _attr(value: str) -> str:
    return html.escape(value, quote=True)


def _url_for(out: Path, page: Path, site: str) -> str:
    rel = page.relative_to(out).as_posix()[: -len("index.html")]
    return f"{site}/ferp/" + rel if rel else f"{site}/ferp/"


def _lang_for(page: Path, out: Path) -> str:
    first = page.relative_to(out).as_posix().split("/")[0]
    return first if first in LANGS else "ar"


def _block(url: str, title: str, desc: str, site: str, lang: str) -> str:
    image = f"{site}/ferp/{lang}/assets/img/ferp-logo.png"
    graph = [
        {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "FERP",
            "alternateName": "فيرب",
            "url": f"{site}/ferp/ar/",
            "logo": f"{site}/ferp/ar/assets/img/ferp-logo.png",
            "email": "ferp@ultimate-eg.net",
            "telephone": "+201029927423",
            "areaServed": ["EG", "LY", "SA"],
            "parentOrganization": {"@type": "Organization", "name": "Ultimate Solutions"},
        },
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "FERP",
            "alternateName": "فيرب",
            "url": f"{site}/ferp/ar/",
            "inLanguage": ["ar", "en", "fr", "tr"],
        },
        {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "url": url,
            "name": title,
            "description": desc,
            "inLanguage": lang,
            "isPartOf": {"@type": "WebSite", "url": f"{site}/ferp/ar/"},
        },
    ]
    ld = json.dumps(graph, ensure_ascii=False, separators=(",", ":"))
    return "\n".join(
        [
            START,
            f'<link rel="canonical" href="{_attr(url)}">',
            f'<meta property="og:url" content="{_attr(url)}">',
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="FERP">',
            f'<meta property="og:title" content="{_attr(title)}">',
            f'<meta property="og:description" content="{_attr(desc)}">',
            f'<meta property="og:image" content="{_attr(image)}">',
            f'<meta property="og:locale" content="{LOCALES.get(lang, "ar_AR")}">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:url" content="{_attr(url)}">',
            f'<meta name="twitter:title" content="{_attr(title)}">',
            f'<meta name="twitter:description" content="{_attr(desc)}">',
            f'<meta name="twitter:image" content="{_attr(image)}">',
            f'<script type="application/ld+json">{ld}</script>',
            END,
        ]
    )


OLD_OG = re.compile(r'\s*<meta property="og:(?:title|description|image)"[^>]*>', re.I)


def apply(out: Path, site: str, indexable: bool = False) -> dict:
    """Tag every page and write sitemap.xml + robots.txt.

    indexable=False keeps the pages out of search results (the preview host);
    flip INDEXABLE in build_ferp_site.py once the site lives on its final domain.
    """
    out = Path(out)
    site = site.rstrip("/")
    pages = sorted(out.rglob("index.html"))
    urls = []
    for page in pages:
        raw = page.read_text(encoding="utf-8")
        raw = re.sub(r"\n?" + re.escape(START) + r".*?" + re.escape(END), "", raw, flags=re.S)
        raw = OLD_OG.sub("", raw)
        if indexable:
            raw = re.sub(r'<meta name="robots" content="[^"]*">',
                         '<meta name="robots" content="index, follow, max-image-preview:large">', raw)
        url = _url_for(out, page, site)
        lang = _lang_for(page, out)
        title = _text(r"<title>(.*?)</title>", raw, "FERP")
        desc = _text(r'<meta name="description" content="(.*?)"', raw, "")
        if not desc:
            desc = _text(r"<h1[^>]*>(.*?)</h1>", raw, title)
        block = _block(url, title, desc, site, lang)
        if "</head>" not in raw:
            continue
        raw = raw.replace("</head>", block + "\n</head>", 1)
        page.write_text(raw, encoding="utf-8")
        urls.append(url)

    uniq = sorted(set(urls))
    sitemap = "\n".join(
        ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        + [f"  <url><loc>{_attr(u)}</loc></url>" for u in uniq]
        + ["</urlset>", ""]
    )
    (out / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (out / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: " + site + "/sitemap.xml\n", encoding="utf-8"
    )
    return {"pages": len(pages), "urls": len(uniq)}


if __name__ == "__main__":
    import sys

    repo = Path(__file__).resolve().parents[1]
    site = "https://ferp-support.pages.dev"
    build = Path(__file__).with_name("build_ferp_site.py")
    m = re.search(r"^SITE\s*=\s*['\"]([^'\"]+)['\"]", build.read_text(encoding="utf-8"), re.M)
    if m:
        site = m.group(1)
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else repo / "frontend" / "ferp"
    print(apply(target, site), "site:", site)
