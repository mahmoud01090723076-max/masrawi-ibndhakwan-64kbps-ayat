#!/usr/bin/env python3
"""Isolated verification of suspect files (recall < 0.65): transcribe the produced mp3 alone
and decide short-but-complete vs blocked.
Usage: verify_iso.py <surah>
Writes reports/verify_iso_NNN.json : {surah, results:[{key, recall_page, recall_iso, verdict, asr}]}
"""
import json, os, sys, time
from faster_whisper import WhisperModel
sys.path.insert(0, "/downloads/work")
from align import sim
from qtext_build import norm

W = "/downloads/work"
THRESH = 0.65
ISO_MODEL = "small"

def expected_by_key():
    d = {}
    for f in os.listdir(f"{W}/exp"):
        if not f.startswith("page_"):
            continue
        for it in json.load(open(f"{W}/exp/{f}"))["items"]:
            d.setdefault(it["key"], []).extend([w["norm"] for w in it["words"]])
    return d

def recall(expected, asr_words):
    """Greedy monotone match of expected words against asr words using align.sim."""
    j = 0
    hit = 0
    for e in expected:
        best = -1
        for k in range(j, min(len(asr_words), j + 4)):
            if sim(e, asr_words[k]) >= 0.45:
                best = k
                break
        if best >= 0:
            hit += 1
            j = best + 1
    return hit / max(1, len(expected))

def main(S):
    rep = json.load(open(f"{W}/reports/build_{S:03d}.json"))
    exp = expected_by_key()
    todo = [f for f in rep["files"] if f.get("size") and (f["recall"] < THRESH)]
    out = []
    if todo:
        m = WhisperModel(ISO_MODEL, device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
        for f in todo:
            mp3 = f"{W}/out/{f['key']}.mp3"
            segs, info = m.transcribe(mp3, language="ar", beam_size=5, word_timestamps=True,
                                      vad_filter=False, condition_on_previous_text=False)
            words, texts = [], []
            for s in segs:
                texts.append(s.text.strip())
                words += [norm(w.word) for w in (s.words or [])]
            text = " ".join(texts)
            r = recall(exp.get(f["key"], []), [w for w in words if w])
            out.append({"key": f["key"], "recall_page": f["recall"], "recall_iso": round(r, 3),
                        "verdict": "short_but_complete" if r >= THRESH else "block",
                        "asr": text, "dur": f["dur"]})
    res = {"surah": S, "checked": len(out), "results": out}
    json.dump(res, open(f"{W}/reports/verify_iso_{S:03d}.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"surah": S, "checked": len(out),
                      "blocked": [x["key"] for x in out if x["verdict"] == "block"],
                      "sbc": [x["key"] for x in out if x["verdict"] == "short_but_complete"]}))

if __name__ == "__main__":
    main(int(sys.argv[1]))
