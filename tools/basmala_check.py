import json, os, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected, coverage

W = "/downloads/work"
exp = expected()
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
rows = []
for S in (1, 2):
    rp = f"{W}/reports/build_{S:03d}.json"
    if not os.path.exists(rp):
        continue
    for f in json.load(open(rp))["files"]:
        if not f["key"].endswith("000"):
            continue
        segs, _ = m.transcribe(f"{W}/out/{f['key']}.mp3", language="ar", beam_size=5,
                               word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
        got = "".join(norm(w.word) for s in segs for w in (s.words or []) if norm(w.word))
        want = "".join(exp.get(f["key"], []))
        rows.append({"key": f["key"], "dur": f["dur"], "cov": round(coverage(want, got), 3),
                     "suspect_short": f["dur"] < 4.6,
                     "verdict": "ok" if coverage(want, got) >= 0.85 else "check"})
print(json.dumps(rows, ensure_ascii=False))
