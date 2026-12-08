#!/bin/bash
# Get a recording that David published from the Descript APP, for the times the connector's publish_project keeps refusing
# ("One or more media files in this project have not finished uploading") although the app itself can publish.
# Runs in the Higgsfield sandbox: share.descript.com and its media hosts are not reachable from the cloud session.
# Written from the commands that worked on episode 69 (Dec 7 2026).
#
#   bash sharelink.sh <share link> <workdir>          reads the share page, saves the signed addresses in <workdir>/src
#                                                     (download.url, hls.url, transcript.url) and prints how the download answers now
#   bash sharelink.sh <share link> <workdir> poll     run with background:true. Asks every 20 s for up to 13 minutes and writes
#                                                     <workdir>/src/poll.log; the last line reads READY once the download answers 206
# Until Descript has finished the export on its side the download answers 429 ("preparing download, retry later") and the
# stream 404; on episode 69 that took about twelve minutes after David pressed Publish. If poll ends without READY, run it again.
# Then, as a background command of its own (episode 69: 6.8 GB, down in about three minutes):
#   cd <workdir> && curl -sS -L --retry 3 -C - -o full.mp4 "$(cat src/download.url)" && ffprobe -v error -show_entries format=duration,size -of default=nw=1 full.mp4
# The addresses are signed and stop working about a day after the page is read: read the page again for fresh ones.
# The share page is public to anyone with the link: tell David he can set it back to private once the file is in the sandbox.
set -e
LINK=$1; DIR=$2; MODE=${3:-read}
[ -n "$LINK" ] && [ -n "$DIR" ] || { echo "usage: bash sharelink.sh <share link> <workdir> [poll]"; exit 1; }
mkdir -p "$DIR/src"; cd "$DIR/src"
if [ "$MODE" != poll ] || [ ! -s download.url ]; then
  code=$(curl -sL -A 'Mozilla/5.0' -o page.html -w '%{http_code}' "$LINK")
  echo "share page: HTTP $code, $(wc -c < page.html) bytes"
  python3 - <<'PY'
import re, html
s = open('page.html', encoding='utf-8', errors='ignore').read()
pats = (('hls', r'https://api\.descript\.com/v2/published_projects/[0-9a-f-]+/hls\?[^"\\<> ]+'),
        ('download', r'https://api\.descript\.com/v2/published_projects/[0-9a-f-]+/download\?[^"\\<> ]+'),
        ('transcript', r'https://[a-z0-9-]+\.storage\.googleapis\.com/[0-9a-f-]+/transcript\.json\?[^"\\<> ]+'))
for key, pat in pats:
    m = re.search(pat, s)
    if m:
        open(key + '.url', 'w').write(html.unescape(m.group(0)).replace('\\u0026', '&')); print(key, 'address saved')
    else:
        print(key, 'address NOT FOUND on the page' + (' (the page layout may have changed: look at src/page.html)' if key == 'download' else ''))
PY
  [ -s download.url ] || exit 1
fi
ask() { curl -s -o dl.txt -D dl.hdr -w '%{http_code}' -r 0-0 -L "$(cat download.url)"; }
if [ "$MODE" = poll ]; then
  : > poll.log
  for i in $(seq 1 38); do
    d=$(ask); echo "$(date -u +%H:%M:%S) download $d" >> poll.log
    if [ "$d" = 206 ] || [ "$d" = 200 ]; then echo READY >> poll.log; break; fi
    sleep 20
  done
  tail -2 poll.log
else
  d=$(ask); echo "download answers $d $( [ "$d" = 206 ] || [ "$d" = 200 ] && echo '(ready)' || echo "(not ready: $(head -c 120 dl.txt))")"
  grep -i -E 'content-range' dl.hdr | tail -1 | tr -d '\r'
fi
