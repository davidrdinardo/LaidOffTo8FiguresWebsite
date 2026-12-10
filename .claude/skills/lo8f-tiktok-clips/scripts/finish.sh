#!/bin/bash
# usage: finish.sh <key> <descript download url | path to a local mp4> [workdir]
# Needs in workdir: hook_<key>_{tt,yt,ig}.png, label_<key>.png, label_<key>_ig.png (from hookstyle.py) and <key>_ref.txt (the exact words spoken).
# The Descript cut must carry NO captions and NO text layers: this script adds the captions, the hook title and the tag.
# Produces <key>_tt.mp4, <key>_yt.mp4 and <key>_ig.mp4 (TikTok, YouTube Shorts, Instagram Reel; captions from 3.0 s, hook over 0-3.0 s, tag for the whole clip, audio at about -14 LUFS),
# plus <key>_cuts.jpg, <key>_sheet.jpg and <key>_ytsheet.jpg (YouTube frames, then Instagram frames). It does NOT upload: look at the sheets first, then run put.sh.
# Stops with an error when any part of the cut is letterboxed, flashes another camera or cuts inside its first or last second (framecheck.py; look at <key>_cuts.jpg),
# when the reference text does not match the audio, or when the loudness misses the target. FRAMECHECK_OK=1 in front of the command accepts a flash or an end cut after a look; never bars.
# Also prints, without stopping: every word where the reference and the audio differ (captions.py), where the face sits in each 4 s block (facecheck.py) and the echo strength.
set -e; K=$1; SRC=$2; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "${3:-/home/user/shorts}"
case "$SRC" in http*) curl -sL -o ${K}_raw.mp4 "$SRC";; *) [ "$SRC" -ef ${K}_raw.mp4 ] || cp "$SRC" ${K}_raw.mp4;; esac
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ${K}_raw.mp4)
echo "raw $(stat -c %s ${K}_raw.mp4) bytes, $DUR s"
FO=$(python3 -c "print(max(0,$DUR-0.06))")   # 30 ms fade in, 60 ms fade out: a cut that starts or ends on a word otherwise clicks
python3 "$HERE/framecheck.py" ${K}_raw.mp4 ${K}_cuts.jpg
python3 "$HERE/captions.py" $K .
for V in tt yt ig; do
  LAB=label_${K}.png; if [ $V = ig ]; then [ -f hook_${K}_ig.png ] || continue; LAB=label_${K}_ig.png; fi
  ffmpeg -v error -y -i ${K}_raw.mp4 -f concat -safe 0 -i ${K}_caps.txt -i hook_${K}_${V}.png -i $LAB \
    -filter_complex "[1:v]fps=30,format=rgba[c];[0:v][c]overlay=0:934:eof_action=pass[a];[a][2:v]overlay=0:0:enable='between(t,0,3.0)'[b];[b][3:v]overlay=0:0[v]" \
    -map "[v]" -map 0:a -af "afade=t=in:d=0.03,afade=t=out:st=$FO:d=0.06,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -t $DUR \
    -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart ${K}_${V}.mp4
  LUFS=$(ffmpeg -hide_banner -nostats -i ${K}_${V}.mp4 -vn -af ebur128 -f null - 2>&1 | awk '/Integrated loudness/{f=1} f&&$1=="I:"{print $2; exit}')
  echo "${K}_${V} $(stat -c %s ${K}_${V}.mp4) bytes, $(ffprobe -v error -show_entries format=duration -of csv=p=0 ${K}_${V}.mp4) s, $LUFS LUFS"
  python3 -c "import sys; v=float('$LUFS'); sys.exit(0 if -16.5 <= v <= -13 else 'loudness %s LUFS is outside -16.5..-13' % v)"
done
FR=""; for t in 0.0 1.0 2.5 3.4 8 14 22 30; do
  python3 -c "import sys; sys.exit(0 if $t < $DUR - 0.2 else 1)" || continue
  ffmpeg -v error -y -ss $t -i ${K}_tt.mp4 -frames:v 1 -vf scale=270:480 -q:v 5 ${K}_f$t.jpg; FR="$FR ${K}_f$t.jpg"; done
convert $FR +append -quality 72 ${K}_sheet.jpg
FR=""; for V in yt ig; do [ -f ${K}_${V}.mp4 ] || continue; for t in 0.0 1.0 2.5; do ffmpeg -v error -y -ss $t -i ${K}_${V}.mp4 -frames:v 1 -vf scale=270:480 -q:v 5 ${K}_${V}$t.jpg; FR="$FR ${K}_${V}$t.jpg"; done; done
convert $FR +append -quality 72 ${K}_ytsheet.jpg
python3 - <<PY
import subprocess, numpy as np
sr=16000; raw=subprocess.run(['ffmpeg','-v','error','-i','${K}_raw.mp4','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32)
for s in (5,20):
    seg=x[s*sr:(s+8)*sr]
    if len(seg)<sr*4: continue
    seg=seg-seg.mean(); n=len(seg); ml=int(sr*0.12)
    ac=np.correlate(seg,seg[:n-ml],mode='valid'); ac=ac/ac[0]; lags=np.arange(len(ac))/sr*1000; m=(lags>30)&(lags<90); i=np.argmax(ac[m])
    print('echo t=%d lag %.1f ms strength %.3f  (clean < 0.15, echo > 0.3)'%(s,lags[m][i],ac[m][i]))
PY
python3 "$HERE/facecheck.py" ${K}_raw.mp4 || echo "facecheck could not run: look at the framing on the sheets"
echo "FINISHED $K: read the CHECK and LOOK lines above, view ${K}_cuts.jpg, ${K}_sheet.jpg and ${K}_ytsheet.jpg, and only then run put.sh $K (as its own command)"
