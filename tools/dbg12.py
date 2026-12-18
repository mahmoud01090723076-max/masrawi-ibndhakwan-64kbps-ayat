import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected

W = "/downloads/work"
exp = expected()
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
p, cut = 4, 27.92
lo, hi = max(0.0, cut - 4.5), cut + 2.5
wav = f"{W}/tmp/d18.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.3f}", "-to", f"{hi:.3f}",
                "-i", f"{W}/pages/Page_{p:03d}.mp3", "-ac", "1", "-ar", "16000",
                "-c:a", "pcm_s16le", wav], check=True)
segs, _ = m.transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                       vad_filter=False, condition_on_previous_text=False)
for s in segs:
    for w in (s.words or []):
        print(f"{w.start + lo:7.2f} {w.end + lo:7.2f} {w.word}")
os.remove(wav)
print("want 002018:", exp["002018"][:5])
print("prev 002017 tail:", exp["002017"][-4:])
