#!/bin/bash
# usage, in the repo checkout (NOT in the sandbox):  bash .claude/skills/solo-podcast/scripts/sandbox_sync.sh [git ref]
# Prints ONE shell command. Run that command in the Higgsfield sandbox with sandbox_exec and background: true (it takes
# about a minute, and a foreground call is cut off at 60 seconds), then read the end of /home/user/sync.log. It downloads
# this skill's scripts, the lo8f-tiktok-clips scripts and the guest skill's live_check.py from the public GitHub repo at
# one exact commit, checks every file against the sha256 of the copy in this checkout, runs bootstrap.sh (fonts, face
# model, tool check) and installs the text reader that caption_check.py needs.
#   clips scripts -> /home/user/skill/scripts    solo scripts -> /home/user/skill/solo    live_check.py -> /home/user/skill/guest
# The log must end with "text reader ready": that line is printed only when every checksum matched and bootstrap passed. The sandbox is wiped after about a day idle, so run this at the start of every job.
# The commit has to be on GitHub: push first (the default ref is HEAD). If the repo is ever made private the downloads
# answer 404 and the command says so; then write the files into those folders with heredocs and compare sha256sum by hand.
set -e
cd "$(git rev-parse --show-toplevel)"
REF=${1:-$(git rev-parse HEAD)}
SLUG=$(git remote get-url origin | sed -E 's#\.git$##' | awk -F/ '{print $(NF-1) "/" $NF}')
git branch -r --contains "$REF" 2>/dev/null | grep -q . || echo "WARNING: $REF is not on GitHub yet. Push first, or the downloads will fail." >&2
C=.claude/skills/lo8f-tiktok-clips/scripts; S=.claude/skills/solo-podcast/scripts; G=.claude/skills/podcast-with-guest/scripts
CF=$(cd $C && ls -p | grep -v / | tr '\n' ' '); SF=$(cd $S && ls -p | grep -v / | grep -v '^sandbox_sync.sh$' | tr '\n' ' ')
echo "(mkdir -p /home/user/skill/scripts /home/user/skill/solo /home/user/skill/guest /home/user/pylib && cd /home/user/skill && B=https://raw.githubusercontent.com/$SLUG/$REF/.claude/skills && for f in ${CF}; do curl -fsSL -o scripts/\$f \$B/lo8f-tiktok-clips/scripts/\$f || echo \"DOWNLOAD FAILED \$f (is the commit pushed, is the repo still public?)\"; done && for f in ${SF}; do curl -fsSL -o solo/\$f \$B/solo-podcast/scripts/\$f || echo \"DOWNLOAD FAILED \$f\"; done && curl -fsSL -o guest/live_check.py \$B/podcast-with-guest/scripts/live_check.py && sha256sum -c <<'SUMS' && bash scripts/bootstrap.sh && { PYTHONPATH=/pkg/:/home/user/pylib python3 -c 'import rapidocr_onnxruntime' 2>/dev/null || PYTHONPATH=/pkg/ python3 -m pip install -q --no-cache-dir --target /home/user/pylib rapidocr-onnxruntime 2>&1 | grep -v notice; true; } && PYTHONPATH=/pkg/:/home/user/pylib python3 -c 'import rapidocr_onnxruntime; print(\"text reader ready\")'"
(cd $C && sha256sum $CF | sed 's#  #  scripts/#'); (cd $S && sha256sum $SF | sed 's#  #  solo/#'); (cd $G && sha256sum live_check.py | sed 's#  #  guest/#')
echo "SUMS"
echo ") > /home/user/sync.log 2>&1"
