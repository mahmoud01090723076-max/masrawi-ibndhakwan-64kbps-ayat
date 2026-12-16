import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
W = "/downloads/work"
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
for (p, lo, hi) in ((58, 226.0, 232.9), (59, 0.0, 12.0)):
    wav = f"{W}/tmp/chk_{p}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.2f}", "-to", f"{hi:.2f}",
                    "-i", f"{W}/pages/Page_{p:03d}.mp3", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = m.transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                           vad_filter=False, condition_on_previous_text=False)
    txt = " ".join(s.text.strip() for s in segs)
    ws = [(round(w.start + lo, 1), w.word) for s in segs for w in (s.words or [])]
    os.remove(wav)
    print(p, "->", txt[:160])
    print("   ", ws[:10])
print("3:69 end:", json.load(open(f"{W}/exp/page_058.json"))["items"][-2]["words"][-3:])
print("3:70 words:", [w["raw"] for w in json.load(open(f"{W}/exp/page_058.json"))["items"][-1]["words"]])
