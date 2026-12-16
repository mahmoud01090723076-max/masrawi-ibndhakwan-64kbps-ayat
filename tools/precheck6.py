import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from align import sim
from file_coverage_gate import expected

W = "/downloads/work"
exp = expected()
keys = ["002005", "002018", "002048", "002073", "002153", "002223"]
rep = {f["key"]: f for f in json.load(open(f"{W}/reports/build_002.json"))["files"]}
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
for key in keys:
    f = rep[key]
    p, t0, t1 = f["segs"][0]
    want = exp[key][0]
    lo, hi = max(0.0, t0 - 1.2), t0 + 2.5
    wav = f"{W}/tmp/pre_{key}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.3f}", "-to", f"{hi:.3f}",
                    "-i", f"{W}/pages/Page_{p:03d}.mp3", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = m.transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                           vad_filter=False, condition_on_previous_text=False)
    ws = [{"n": norm(w.word), "s": round(w.start + lo, 2)} for s in segs for w in (s.words or [])]
    os.remove(wav)
    hits = [(w["s"], w["n"]) for w in ws if w["n"] and sim(want, w["n"]) >= 0.55]
    before = [h for h in hits if h[0] < t0 - 0.05]
    print(json.dumps({"key": key, "cut": round(t0, 2), "want": want,
                      "window_words": [(w["s"], w["n"]) for w in ws if w["n"]][:6],
                      "first_word_before_cut": before,
                      "verdict": "SWALLOWED" if before else "ok"}, ensure_ascii=False))
