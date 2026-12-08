#!/bin/bash
# usage, in the repo checkout (NOT in the sandbox):  bash .claude/skills/podcast-with-guest/scripts/sandbox_sync.sh [git ref]
# Prints ONE shell command. Run that command in the Higgsfield sandbox (sandbox_exec with timeout_seconds 120; it takes about half a minute). It downloads this skill's
# scripts and the lo8f-tiktok-clips scripts from the public GitHub repo at one exact commit, checks every file against the
# sha256 of the copy in this checkout, and runs the clips bootstrap.sh (fonts, face model, tool check).
#   clips scripts -> /home/user/skill/scripts      this skill's scripts -> /home/user/skill/guest
# The sandbox is wiped after about a day idle, so run this at the start of every job.
# The commit has to be on GitHub: push first (the default ref is HEAD). If the repo is ever made private the downloads
# answer 404 and the command says so; then write the files into those two folders with heredocs and compare sha256sum by hand.
set -e
cd "$(git rev-parse --show-toplevel)"
REF=${1:-$(git rev-parse HEAD)}
SLUG=$(git remote get-url origin | sed -E 's#\.git$##' | awk -F/ '{print $(NF-1) "/" $NF}')
git branch -r --contains "$REF" 2>/dev/null | grep -q . || echo "WARNING: $REF is not on GitHub yet. Push first, or the downloads will fail." >&2
# The checksums below come from the files on disk, the downloads from $REF: they only agree when the two are the same.
git diff --quiet "$REF" -- .claude/skills/lo8f-tiktok-clips/scripts .claude/skills/podcast-with-guest/scripts 2>/dev/null || echo "WARNING: the scripts on disk differ from $REF (uncommitted edits, or a ref that is not this checkout). Commit and push first, or the sha256 check in the sandbox will print FAILED." >&2
C=.claude/skills/lo8f-tiktok-clips/scripts; G=.claude/skills/podcast-with-guest/scripts
CF=$(cd $C && ls -p | grep -v / | tr '\n' ' '); GF=$(cd $G && ls -p | grep -v / | grep -v '^sandbox_sync.sh$' | tr '\n' ' ')
echo "mkdir -p /home/user/skill/scripts /home/user/skill/guest && cd /home/user/skill && B=https://raw.githubusercontent.com/$SLUG/$REF/.claude/skills && for f in ${CF}; do curl -fsSL -o scripts/\$f \$B/lo8f-tiktok-clips/scripts/\$f || echo \"DOWNLOAD FAILED \$f (is the commit pushed, is the repo still public?)\"; done && for f in ${GF}; do curl -fsSL -o guest/\$f \$B/podcast-with-guest/scripts/\$f || echo \"DOWNLOAD FAILED \$f\"; done && sha256sum -c <<'SUMS' && bash scripts/bootstrap.sh"
(cd $C && sha256sum $CF | sed 's#  #  scripts/#'); (cd $G && sha256sum $GF | sed 's#  #  guest/#')
echo "SUMS"
