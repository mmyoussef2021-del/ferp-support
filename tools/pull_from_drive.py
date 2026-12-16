#!/usr/bin/env python3
"""Pull every video the FERP site embeds from Google Drive to a local folder.

Reads tools/videos_manifest.csv (lang,page,drive_id,bytes,file,title,section) and
downloads each Drive file through its public link-sharing URL, so no Google
login is needed. Files land at <out>/<lang>/v<page:03d>.mp4, the exact key
switch_to_r2.py expects on the bucket.

Safe to re-run: a file that already exists with the expected size is skipped,
so an interrupted run continues where it stopped.

    python3 tools/pull_from_drive.py --out /srv/ferp-videos
    python3 tools/pull_from_drive.py --out /srv/ferp-videos --only ar:1,en:50
"""
import argparse
import csv
import hashlib
import os
import sys
import urllib.request

URL = "https://drive.usercontent.google.com/download?id=%s&export=download"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
MANIFEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos_manifest.csv")


def key_for(lang, page):
    return "%s/v%03d.mp4" % (lang, int(page))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(drive_id, dest, expected):
    req = urllib.request.Request(URL % drive_id, headers={"User-Agent": UA})
    tmp = dest + ".part"
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        ctype = r.headers.get("Content-Type", "")
        if "text/html" in ctype:
            body = r.read(400).decode("utf-8", "replace")
            os.unlink(tmp)
            raise RuntimeError("Drive returned an HTML page instead of the video: %s" % body[:120])
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    got = os.path.getsize(tmp)
    if expected and got != expected:
        os.unlink(tmp)
        raise RuntimeError("size mismatch: expected %d, got %d" % (expected, got))
    os.replace(tmp, dest)
    return got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="destination folder")
    ap.add_argument("--only", default="", help="comma list like ar:1,en:50 to fetch a subset")
    args = ap.parse_args()

    only = set(args.only.split(",")) if args.only.strip() else None
    rows = list(csv.DictReader(open(MANIFEST, encoding="utf-8")))
    done = skipped = failed = 0
    total_bytes = 0
    for row in rows:
        lang, page = row["lang"], int(row["page"])
        if only and "%s:%d" % (lang, page) not in only:
            continue
        dest = os.path.join(args.out, key_for(lang, page))
        expected = int(row["bytes"] or 0)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if os.path.exists(dest) and (not expected or os.path.getsize(dest) == expected):
            skipped += 1
            total_bytes += os.path.getsize(dest)
            continue
        if row["drive_id"].startswith("local:"):
            print("skip local file (already in the repo):", row["drive_id"])
            continue
        try:
            size = download(row["drive_id"], dest, expected)
        except Exception as e:
            failed += 1
            print("FAILED %s v%03d (%s): %s" % (lang, page, row["file"], e))
            continue
        done += 1
        total_bytes += size
        print("ok %-42s %6.1f MB  %s" % (key_for(lang, page), size / 1048576, row["file"]))
    print("\ndownloaded %d, skipped %d, failed %d, total %.2f GB" % (done, skipped, failed, total_bytes / 1073741824))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
