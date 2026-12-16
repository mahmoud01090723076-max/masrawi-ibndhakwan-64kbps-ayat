import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
W = "/downloads/work"
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
wav = f"{W}/tmp/p99.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "66.0", "-to", "80.0",
                "-i", f"{W}/pages/Page_099.mp3", "-ac", "1", "-ar", "16000",
                "-c:a", "pcm_s16le", wav], check=True)
segs, _ = m.transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                       vad_filter=False, condition_on_previous_text=False)
for s in segs:
    print(round(s.start + 66, 2), s.text)
p = subprocess.run(["ffmpeg", "-v", "info", "-ss", "69.0", "-to", "75.5", "-i",
                    f"{W}/pages/Page_099.mp3", "-af", "volumedetect", "-f", "null", "-"],
                   capture_output=True, text=True)
import re
mm = re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr)
print("mean_db 69-75.5:", mm.group(1) if mm else None)
os.remove(wav)
