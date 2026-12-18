#!/usr/bin/env python3
"""Surah-end gate (per surah, computed on the fly):
 (a) the last ayah's LAST expected word must be matched, and its time inside the file;
 (b) the next surah's basmala must not start before the last file's end;
 (c) the last file's own tail (small) must not contain the basmala words.
Usage: surah_end_gate.py <surah> [...]   -> writes reports/surah_end_<S>.json
"""
import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected

W = "/downloads/work"
BASMALA = ["بسم", "الله", "الرحمن", "الرحيم"]

_m = None
def model():
    global _m
    if _m is None:
        _m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    return _m

def tail_words(mp3, dur, span=8.0):
    lo = max(0.0, dur - span)
    wav = f"{W}/tmp/end_{os.getpid()}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.2f}", "-i", mp3,
                    "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = model().transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                                 vad_filter=False, condition_on_previous_text=False)
    ws = [norm(w.word) for s in segs for w in (s.words or [])]
    os.remove(wav)
    return [w for w in ws if w]

def check(S, exp=None):
    exp = exp or expected()
    files = [f for f in json.load(open(f"{W}/reports/build_{S:03d}.json"))["files"] if f.get("size")]
    last = files[-1]
    p, t0, t1 = last["segs"][-1]
    al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
    keys = [i["key"] for i in al["items"]]
    rec = {"surah": S, "last": last["key"], "page": p, "end": round(t1, 2), "issues": []}
    # (a) last expected word matched
    it = next((x for x in al["items"] if x["key"] == last["key"]), None)
    if it is None or it["last_t"] is None:
        rec["issues"].append("last_word_unmatched")
    else:
        rec["last_word_t"] = round(it["last_t"], 2)
        if it["last_t"] > t1 + 0.05:
            rec["issues"].append("last_word_after_end")
    # (b) next surah basmala position
    nxt = f"{S + 1:03d}000"
    if S < 114 and nxt in keys:
        b = al["items"][keys.index(nxt)]
        rec["basmala_t"] = None if b["first_t"] is None else round(b["first_t"], 2)
        if b["first_t"] is not None and b["first_t"] < t1 - 0.35:
            rec["issues"].append("basmala_inside_last_file")
    # (c) basmala words heard inside the last file's tail
    tw = tail_words(f"{W}/out/{last['key']}.mp3", last["dur"])
    hits = [w for w in tw if w in BASMALA]
    rec["tail"] = tw[-6:]
    if len(set(hits)) >= 2:
        rec["issues"].append("basmala_heard_in_tail")
    rec["ok"] = not rec["issues"]
    json.dump(rec, open(f"{W}/reports/surah_end_{S:03d}.json", "w"), ensure_ascii=False, indent=1)
    return rec

if __name__ == "__main__":
    out = [check(int(a)) for a in sys.argv[1:]]
    print(json.dumps(out, ensure_ascii=False))
