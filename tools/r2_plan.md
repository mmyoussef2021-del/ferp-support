# Moving the FERP videos off Google Drive to object storage

Status: prepared, not executed. Nothing has been uploaded and no account has been
created. Mohamed decides the provider and pays for it.

## What is there now

| | files | size |
|---|---|---|
| Arabic | 109 | 359 MB |
| English | 91 | 448 MB |
| French | 90 | 446 MB |
| Turkish | 43 | 229 MB |
| **total** | **333** | **1.45 GB** |

Largest file 19.0 MB, average 4.4 MB. The full list with ids and byte sizes is in
`tools/videos_manifest.csv`.

Every one of those pages currently loads its video from a Google Drive iframe
(`drive.google.com/file/d/<id>/preview`). The files are public (link sharing on,
owned by ahmedkarim582903@gmail.com), so the frame does play — but only after a
second tap on Drive's own play button, roughly 9-10 seconds of black box on a
good connection, and only if the visitor's browser lets a cross-origin Google
frame keep its cookies. That last part is what breaks for people on iOS and in
in-app browsers, and it is the reason the site should stop depending on Drive.

## One thing to know before pulling

The video folders are shared as *view only with download disabled*, so the public
download URL refuses:

    https://drive.usercontent.google.com/download?id=<id>&export=download
    -> "the owner hasn't given you permission to download this file"

Two ways round it, both verified:

1. **As the owner** (the connected ahmedkarim582903 account): the Drive API
   download works and returned the exact expected byte size. `tools/pull_via_agent.sh`
   does this for all 333 files.
2. **Enable "Viewers can download"** on the folder in Drive, then
   `tools/pull_from_drive.py --out <dir>` works from anywhere with no login.

Option 1 needs nothing from Mohamed. Option 2 is one switch in Drive sharing.

## Target layout on the bucket

    <bucket>/
      ar/v001.mp4 ... ar/v109.mp4
      en/v001.mp4 ... en/v091.mp4
      fr/v001.mp4 ... fr/v090.mp4
      tr/v001.mp4 ... tr/v043.mp4

Plain ASCII keys, one file per page number, so the page template can build the
URL from its own language and page number with no lookup table.

## Steps

1. Pull the files (owner route), in two steps because the download tool and the
   working folder sit on different filesystems in the agent sandbox:
   `tools/pull_via_agent.sh /tmp/ferp_pull_queue.jsonl`   # downloads, writes a queue
   `tools workspace put --path /tmp/ferp_pull_queue.jsonl`
   `python3 tools/stage_pulled.py --queue /tmp/ferp_pull_queue.jsonl --out /srv/ferp-videos`
   Expect 333 files, 1.45 GB, one size check per file. Tested on two files:
   the owner download returned 2,080,863 bytes for ar/v001 and 2,983,199 for
   ar/v010, both matching the manifest exactly, and both staged correctly.
2. Create the bucket and upload. Cloudflare R2 example:
   `rclone copy /tmp/ferp-videos r2:ferp-videos --checksum --progress`
   (rclone with an R2 remote, or `wrangler r2 object put` per file).
3. Turn on public read: bind a custom domain such as `video.ultimate-erp.net`
   to the bucket (recommended over the `r2.dev` dev domain, which is rate limited).
4. Rewrite the pages:
   `python3 tools/switch_to_r2.py --base https://video.ultimate-erp.net`
   This replaces the cover button + iframe with a native `<video>` that has the
   existing local thumbnail as its poster, keeps a direct link under the player,
   and is idempotent (pages already switched are marked `data-player="r2"`).
   Test it first with `--root <copy> --dry-run`.
5. Check the copy locally: serve `frontend/` and confirm every internal link is
   200 (`tools/site_fix.py` plus the link crawl used for this repair).
6. Deploy, then confirm in a real browser that the video plays with one tap on
   desktop and on a phone.
7. Keep Drive as the master archive. Nothing is deleted from it.

Rollback: the switch is one commit; `git revert` puts the Drive player back.

## Cost at this size

| option | storage | traffic | monthly |
|---|---|---|---|
| Cloudflare R2 | 1.45 GB, inside the 10 GB free tier | egress free | **$0** |
| Cloudflare R2 past the free tier | 1.45 GB × $0.0185/GB-month | egress free | ~$0.03 |
| bunny.net | ~$0.01/GB | $0.06/GB for Middle East & Africa, $1/month minimum | **$1** |
| Backblaze B2 | $6.95/TB-month | free egress up to 3× stored | ~$0.01 |
| Render (the app itself) | on the service disk | 5 GB/month included, then $0.15/GB | one full library view is 1.45 GB, so this is the expensive one |

Prices read from the providers' own pricing pages on 16 Dec 2026. R2's free tier
covers storage, the free egress is the reason it wins here: the site's audience
watches the videos, so traffic, not storage, is what would cost money anywhere
else.

## What this does not fix

The localized libraries are smaller than the Arabic one because those videos were
never produced: English has 91 of the 109 topics, French 90, Turkish 43. The
missing page numbers (en 92-109, fr 91-109, tr 44-109) are not a build bug and
nothing on the site links to them; they return 404 because there is no video to
show. Creating those pages would mean embedding a video that does not exist.
