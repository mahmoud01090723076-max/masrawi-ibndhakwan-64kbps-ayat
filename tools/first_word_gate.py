#!/usr/bin/env python3
"""First-word presence gate (main's simplest form):
For every unit boundary, cut [t-6, t+2] from the page master, transcribe it alone, and ask:
was the FIRST word of the new ayah heard BEFORE the boundary? Presence, not timing.
Usage: first_word_gate.py <surah> [<surah> ...] [--max N]
"""
import json, os, re, subprocess, sys
sys.path.insert(0, "/downloads/work")
from align import sim
from qtext_build import norm

W = "/downloads/work"
PRE, POST = 6.0, 2.0
_model = None
MODEL = "base"

def model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    return _model

def transcribe(mp3, t0, t1):
    wav = f"{W}/tmp/fw_{os.getpid()}.wav"
    os.makedirs(f"{W}/tmp", exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}",
                    "-i", mp3, "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = model().transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                                 vad_filter=False, condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in (s.words or []):
            out.append({"n": norm(w.word), "start": w.start + t0, "end": w.end + t0})
    os.remove(wav)
    return out

def expected():
    d = {}
    for f in sorted(os.listdir(f"{W}/exp")):
        if f.startswith("page_"):
            for it in json.load(open(f"{W}/exp/{f}"))["items"]:
                d.setdefault(it["key"], []).extend([w["norm"] for w in it["words"]])
    return d

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    maxn = int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--max=")), "1000"))
    exp = expected()
    rows = []
    for S in [int(a) for a in args]:
        rp = f"{W}/reports/build_{S:03d}.json"
        if not os.path.exists(rp):
            continue
        files = json.load(open(rp))["files"]
        for i in range(len(files) - 1):
            a, b = files[i], files[i + 1]
            if not a.get("segs") or not b.get("segs"):
                continue
            pa, _, ea = a["segs"][-1]
            pb, sb, _ = b["segs"][0]
            if pa != pb:
                continue
            want = [w for w in exp.get(b["key"], []) if w]
            if not want:
                continue
            rows.append({"surah": S, "page": pb, "prev": a["key"], "key": b["key"],
                         "t": sb, "want": want[0]})
    rows = rows[:maxn]
    res = []
    for r in rows:
        mp3 = f"{W}/pages/Page_{r['page']:03d}.mp3"
        dur = json.load(open(f"{W}/asr/page_{r['page']:03d}.json"))["duration"]
        t0 = max(0.0, r["t"] - PRE)
        t1 = min(dur, r["t"] + POST)
        ws = transcribe(mp3, t0, t1)
        hits = [w for w in ws if w["n"] and sim(r["want"], w["n"]) >= 0.5]
        before = [w for w in hits if w["start"] < r["t"] - 0.05]
        r.update({"verdict": "defect" if before else ("ok" if hits else "unknown"),
                  "hits": [(round(w["start"], 2), round(w["end"], 2), w["n"]) for w in hits][:4]})
        res.append(r)
    bad = [r for r in res if r["verdict"] == "defect"]
    unk = [r for r in res if r["verdict"] == "unknown"]
    json.dump(res, open(f"{W}/reports/first_word_{args[0]}.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"checked": len(res), "defects": len(bad), "unknown": len(unk),
                      "bad": [(r["key"], r["page"], r["t"], r["hits"]) for r in bad][:10],
                      "unk": [(r["key"], r["t"]) for r in unk][:6]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
