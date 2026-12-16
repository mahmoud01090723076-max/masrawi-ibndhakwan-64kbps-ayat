import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
W = "/downloads/work"
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
rep = {f["key"]: f for f in json.load(open(f"{W}/reports/build_004.json"))["files"]}
for key in ("004004",):
    f = rep[key]
    p, t0, t1 = f["segs"][0]
    lo, hi = max(0.0, t0 - 5.0), t0 + 3.0
    wav = f"{W}/tmp/k.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.2f}", "-to", f"{hi:.2f}",
                    "-i", f"{W}/pages/Page_{p:03d}.mp3", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = m.transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                           vad_filter=False, condition_on_previous_text=False)
    print(key, "cut", round(t0, 2))
    for s in segs:
        for w in (s.words or []):
            print(f"  {w.start + lo:7.2f} {w.end + lo:7.2f} {w.word}")
    os.remove(wav)
print("prev 004003 tail:", [w for w in json.load(open(f"{W}/exp/page_077.json"))["items"] if w["key"] == "004003"][0]["words"][-3:])
