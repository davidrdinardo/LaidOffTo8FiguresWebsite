"""Word timings for a stretch of the recording.  usage: python3 words.py <src.mp4> <start s> <end s>   -> one line per word: start end word (times in the SOURCE)"""
import sys, subprocess, tempfile, os
from faster_whisper import WhisperModel
src, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
wav = tempfile.mktemp(suffix='.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-t', str(t1 - t0), '-i', src, '-vn', '-ac', '1', '-ar', '16000', wav], check=True)
m = WhisperModel(os.environ.get('WHISPER', 'small.en'), device='cpu', compute_type='int8')
segs, _ = m.transcribe(wav, word_timestamps=True, vad_filter=False, condition_on_previous_text=False, beam_size=5)
for s in segs:
    for w in s.words: print(f'{t0 + w.start:9.2f} {t0 + w.end:9.2f} {w.word.strip()}')
os.remove(wav)
