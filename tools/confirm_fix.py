import json, os, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected, coverage

W = "/downloads/work"
exp = expected()
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
for key in ("002153", "002223", "002152", "002222"):
    segs, _ = m.transcribe(f"{W}/out/{key}.mp3", language="ar", beam_size=5, word_timestamps=True,
                           vad_filter=False, condition_on_previous_text=False)
    got = "".join(norm(w.word) for s in segs for w in (s.words or []) if norm(w.word))
    want = "".join(exp.get(key, []))
    txt = " ".join(s.text.strip() for s in segs)
    print(json.dumps({"key": key, "cov": round(coverage(want, got), 3), "asr": txt[:110]}, ensure_ascii=False))
