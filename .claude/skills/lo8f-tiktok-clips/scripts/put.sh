#!/bin/bash
# usage: put.sh <key> [workdir]
# Uploads <key>_tt.mp4, <key>_yt.mp4 and <key>_ig.mp4 to their slots in uploads.txt (lines "<key>_tt <media_id> <presigned PUT url>", the last line for a name wins)
# and proves each one landed: the public link must answer with the same byte count as the local file.
# Request the slots (media_upload) only once the files exist and run this within minutes: an old slot answers 400. A slot works once.
# The public link is the upload url's own path (user folder and file name) on the CDN host, so no account id is kept in this file.
cd "${2:-/home/user/shorts}"; K=$1; CDN=${CDN_HOST:-https://d2ol7oe51mr4n9.cloudfront.net}
for V in tt yt ig; do
  [ -f ${K}_${V}.mp4 ] || continue
  read ID UURL < <(grep "^${K}_${V} " uploads.txt | tail -1 | awk '{print $2, $3}')
  [ -n "$ID" ] || { echo "${K}_${V}: no slot in uploads.txt, skipped"; continue; }
  code=$(curl -s -o /dev/null -w '%{http_code}' -X PUT -H "Content-Type: video/mp4" --data-binary @${K}_${V}.mp4 "$UURL" || true)
  size=$(stat -c %s ${K}_${V}.mp4)
  LINK="$CDN/$(echo "$UURL" | sed -E 's#^https?://[^/]+/([^?]+).*#\1#')"
  case "$LINK" in */$ID.mp4) ;; *) echo "${K}_${V}: the upload url does not end in $ID.mp4, check the line in uploads.txt"; continue;; esac
  live=$(curl -sI "$LINK" | tr -d '\r' | awk 'tolower($1)=="content-length:"{print $2}')
  if [ "$code" = 200 ] && [ "$live" = "$size" ]; then echo "${K}_${V} OK $LINK"
  else echo "${K}_${V} FAILED (PUT $code, live size ${live:-none}, want $size): request a NEW slot, add its line to uploads.txt and run again"; fi
done
