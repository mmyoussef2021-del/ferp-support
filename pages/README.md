# Cloudflare Pages deployment

The live site is a Cloudflare Pages project (`ferp-support`, https://ferp-support.pages.dev).

What gets deployed:

- `dist/` = `frontend/ferp/` copied as-is, so the site keeps its `/ferp/<lang>/` paths, plus a root `index.html` that redirects to `/ferp/ar/`.
- `functions/_middleware.js` = the same routing the FastAPI app used: `/ferp/` → `/ferp/ar/`, `/ferp-v2/*` → `/ferp/ar/*`, and any other old path under `/ferp/` → its `/ferp/ar/` counterpart (301).
- `functions/api/chat.js` = the site assistant. It answers only from `_kb.json` (text taken from the site's own pages) plus `_videos.json` (video titles per language) and Groq (`openai/gpt-oss-20b`, falling back to `llama-3.3-70b-versatile`). The key is the `GROQ_API_KEY` secret on the Pages project, never in the bundle. Requests are capped at 500 characters and rate limited per IP.
- Videos are not uploaded here: every video page points at the `ferp-videos-range` Worker in front of the `ferp-videos` Pages project.

Deploy (needs a Cloudflare API token with Pages:Edit):

```bash
cp -r frontend/ferp dist_tmp && mkdir -p dist && mv dist_tmp dist/ferp
cp frontend/ferp/index.html dist/index.html
# sitemap.xml and robots.txt belong at the site root, not under /ferp/
mv dist/ferp/sitemap.xml dist/sitemap.xml
mv dist/ferp/robots.txt dist/robots.txt
npx wrangler pages deploy dist --project-name ferp-support --branch main
```

`functions/_kb.json` is generated from the built pages by `pages/build_kb.py`.

`scripts/build_seo.py` adds canonical, Open Graph, Twitter and JSON-LD tags to every page and writes `sitemap.xml` + `robots.txt`; `scripts/build_ferp_site.py` calls it at the end of a build. The host comes from `SITE` in `scripts/build_ferp_site.py`, so a custom domain is a one-line change.

## Videos

Video bytes are not part of this project. Every video page points at the
`ferp-videos-range` Worker, which serves byte ranges from two Pages projects:
`ferp-videos` (the original 333 files) and `ferp-videos-extra` (videos added
later). The Worker tries the first origin and falls back to the second, so a
new video only needs to be uploaded to `ferp-videos-extra` under the same key
pattern (`ar/vNNN.mp4`, NNN = the page number) and a page built for it.

A new Arabic video means: add it to `frontend/ferp/videos.json`, create
`frontend/ferp/ar/videos/video-<n>/index.html` with the same player markup
(`controlslist="nodownload" disablepictureinpicture oncontextmenu="return false"`),
a thumbnail in `ar/assets/thumbs/<drive id>.jpg`, and update the section page,
the videos listing and the footer counts.
