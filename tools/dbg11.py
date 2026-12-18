import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected

W = "/downloads/work"
exp = expected()
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
cases = [("002082", 12, 130.97), ("002205", 32, 57.77), ("002246", 40, 0.0)]
for key, p, cut in cases:
    lo, hi = max(0.0, cut - 6.0), cut + 2.5
    wav = f"{W}/tmp/dbg_{key}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.3f}", "-to", f"{hi:.3f}",
                    "-i", f"{W}/pages/Page_{p:03d}.mp3", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = m.transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                           vad_filter=False, condition_on_previous_text=False)
    ws = [(round(w.start + lo, 2), w.word) for s in segs for w in (s.words or [])]
    os.remove(wav)
    print(json.dumps({"key": key, "cut": cut, "want2": "".join(exp[key][:2]),
                      "window": ws[:12]}, ensure_ascii=False))
