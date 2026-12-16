#!/usr/bin/env python3
"""Stage the files that pull_via_agent.sh downloaded.

The Drive download tool drops each file in /downloads under its Drive name, and
only the workspace side can see /downloads. So the pull runs in two steps:

  1. pull_via_agent.sh downloads every file and writes a queue of
     (lang, page, bytes, downloaded path). Copy the queue over, then
  2. this script moves each queued file to <out>/<lang>/v<page:03d>.mp4,
     checking the byte size against the manifest on the way.

    python3 tools/stage_pulled.py --queue /tmp/ferp_pull_queue.jsonl --out /srv/ferp-videos
"""
import argparse
import json
import os
import shutil
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--keep", action="store_true", help="copy instead of move")
    args = ap.parse_args()

    ok = bad = 0
    total = 0
    for line in open(args.queue, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        src = item["path"]
        dest = os.path.join(args.out, item["lang"], "v%03d.mp4" % int(item["page"]))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if not os.path.exists(src):
            bad += 1
            print("missing:", src)
            continue
        got = os.path.getsize(src)
        if item.get("bytes") and got != int(item["bytes"]):
            bad += 1
            print("size mismatch %s/%s: want %s got %d" % (item["lang"], item["page"], item["bytes"], got))
            continue
        if args.keep:
            shutil.copyfile(src, dest)
        else:
            os.replace(src, dest)
        ok += 1
        total += got
        print("ok %s/v%03d.mp4 %6.1f MB" % (item["lang"], int(item["page"]), got / 1048576))
    print("\nstaged %d, problems %d, total %.2f GB" % (ok, bad, total / 1073741824))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
