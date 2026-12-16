import json, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from align import sim
from qtext_build import norm

W = "/downloads/work"
key = sys.argv[1] if len(sys.argv) > 1 else "002043"
mp3 = f"{W}/out/{key}.mp3"

exp = []
for f in ("page_007.json",):
    for it in json.load(open(f"{W}/exp/{f}"))["items"]:
        if it["key"] == key:
            exp += [w["norm"] for w in it["words"]]
print("expected:", exp)

for model_name in ("small",):
    m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    for beam in (5, 1):
        segs, info = m.transcribe(mp3, language="ar", beam_size=beam, word_timestamps=True,
                                  vad_filter=False, condition_on_previous_text=False)
        ws = [norm(w.word) for s in segs for w in (s.words or [])]
        ws = [x for x in ws if x]
        j = 0; hit = 0
        for e in exp:
            for k in range(j, min(len(ws), j + 4)):
                if sim(e, ws[k]) >= 0.45:
                    hit += 1; j = k + 1; break
        print(model_name, "beam", beam, "recall", round(hit / max(1, len(exp)), 3),
              "|", " ".join(s.text.strip() for s in segs))
