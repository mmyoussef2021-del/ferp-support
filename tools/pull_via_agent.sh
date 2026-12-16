#!/usr/bin/env bash
# Step 1 of the Drive pull: download every site video as the owner account.
#
# Runs in the Instinct agent sandbox, where `tools` is the Drive client. The
# owner account (ahmedkarim582903@gmail.com) can download even though the folder
# is shared as "view only, download disabled".
#
#   tools/pull_via_agent.sh /tmp/ferp_pull_queue.jsonl [manifest.csv]
#
# Writes a queue of {lang, page, bytes, path}; the downloaded files land in the
# workspace /downloads. Then, on the workspace side:
#   tools workspace put --path /tmp/ferp_pull_queue.jsonl
#   python3 tools/stage_pulled.py --queue /tmp/ferp_pull_queue.jsonl --out /srv/ferp-videos
set -uo pipefail

QUEUE="${1:?usage: pull_via_agent.sh <queue.jsonl> [manifest.csv]}"
MANIFEST="${2:-$(dirname "$0")/videos_manifest.csv}"
ACCT="${DRIVE_ACCOUNT:-gdocsacct-01M8Z7KHZKAMW3YXYJ9WG73AH6}"

: > "$QUEUE"
ok=0; skip=0; fail=0
while IFS=, read -r lang page drive_id bytes file rest; do
  [ "$lang" = "lang" ] && continue
  case "$drive_id" in local:*) skip=$((skip+1)); continue;; esac
  res=$(tools google-drive download --account-id "$ACCT" --file-id "$drive_id" --json)
  if [ -z "$res" ]; then fail=$((fail+1)); echo "FAIL $lang/$page $drive_id"; continue; fi
  python3 - "$lang" "$page" "$bytes" "$res" >> "$QUEUE" <<'PY'
import json, sys
lang, page, want, raw = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
d = json.loads(raw)
print(json.dumps({"lang": lang, "page": int(page), "bytes": int(want) if want else d.get("byte_size"),
                  "path": d["file_path"]}, ensure_ascii=False))
PY
  ok=$((ok+1))
  [ $((ok % 25)) -eq 0 ] && echo "... $ok downloaded"
done < "$MANIFEST"

echo "queued=$ok skipped=$skip failed=$fail"
echo "queue: $QUEUE"
[ "$fail" -eq 0 ]
