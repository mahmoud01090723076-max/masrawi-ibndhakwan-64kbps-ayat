import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
W = "/downloads/work"
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
wav = f"{W}/tmp/k67.wav"
lo, hi = 147.0, 162.0
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo}", "-to", f"{hi}",
                "-i", f"{W}/pages/Page_135.mp3", "-ac", "1", "-ar", "16000",
                "-c:a", "pcm_s16le", wav], check=True)
segs, _ = m.transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                       vad_filter=False, condition_on_previous_text=False)
for s in segs:
    for w in (s.words or []):
        print(f"{w.start + lo:7.2f} {w.end + lo:7.2f} {w.word}")
os.remove(wav)
a = json.load(open(f"{W}/asr/page_135.json"))
print("base words 145-160:", [(round(w['start'],1), w['w']) for w in a["words"] if 145 <= w["start"] <= 160])
