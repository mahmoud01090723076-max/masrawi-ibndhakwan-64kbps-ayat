#!/usr/bin/env python3
"""Transcribe pages with faster-whisper base (beam 1, 1 thread) within a time budget.
Usage: asr_pages.py <start> <end> [budget_s]
Skips pages already transcribed. Writes asr/page_NNN.json
"""
import json, os, sys, time
from faster_whisper import WhisperModel

start, end = int(sys.argv[1]), int(sys.argv[2])
budget = float(sys.argv[3]) if len(sys.argv) > 3 else 95.0
W = "/downloads/work"
os.makedirs(f"{W}/asr", exist_ok=True)

todo = []
for n in range(start, end + 1):
    out = f"{W}/asr/page_{n:03d}.json"
    if os.path.exists(out):
        continue
    if os.path.exists(f"{W}/pages/Page_{n:03d}.mp3"):
        todo.append(n)
if not todo:
    print("nothing to do"); sys.exit(0)

t0 = time.time()
m = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
done = 0
for n in todo:
    if time.time() - t0 > budget:
        break
    audio = f"{W}/pages/Page_{n:03d}.mp3"
    segments, info = m.transcribe(audio, language="ar", beam_size=1, word_timestamps=True,
                                  vad_filter=False, condition_on_previous_text=False)
    words, segs = [], []
    for s in segments:
        segs.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text})
        for w in (s.words or []):
            words.append({"w": w.word, "start": round(w.start, 3), "end": round(w.end, 3),
                          "p": round(w.probability, 3)})
    json.dump({"page": n, "duration": round(info.duration, 3), "words": words,
               "segments": segs}, open(f"{W}/asr/page_{n:03d}.json", "w"), ensure_ascii=False)
    done += 1
print(json.dumps({"done": done, "left": len(todo) - done, "secs": round(time.time() - t0, 1)}))
