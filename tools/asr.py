#!/usr/bin/env python3
"""Word-level ASR for mushaf page audio. Usage: asr.py <audio> <out.json> [model]"""
import json, sys, time
from faster_whisper import WhisperModel

audio, out = sys.argv[1], sys.argv[2]
model_name = sys.argv[3] if len(sys.argv) > 3 else "base"

t0 = time.time()
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
t1 = time.time()
segments, info = m.transcribe(audio, language="ar", beam_size=1, word_timestamps=True,
                              vad_filter=False, condition_on_previous_text=False)
words = []
segs = []
for s in segments:
    segs.append({"start": s.start, "end": s.end, "text": s.text})
    for w in (s.words or []):
        words.append({"w": w.word, "start": w.start, "end": w.end, "p": w.probability})
t2 = time.time()
dur = info.duration
json.dump({"audio": audio, "duration": dur, "model": model_name,
           "load_s": round(t1 - t0, 2), "asr_s": round(t2 - t1, 2),
           "rtf": round((t2 - t1) / dur, 3) if dur else None,
           "segments": segs, "words": words}, open(out, "w"), ensure_ascii=False, indent=1)
print(json.dumps({"duration": round(dur, 2), "asr_s": round(t2 - t1, 1),
                  "rtf": round((t2 - t1) / dur, 3) if dur else None,
                  "words": len(words), "text": " ".join(s["text"].strip() for s in segs)[:300]},
                 ensure_ascii=False))
