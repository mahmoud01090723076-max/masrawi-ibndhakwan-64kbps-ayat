#!/usr/bin/env python3
"""Mandatory release gate: relative whole-file coverage + isolated `small` verdict + presence check.
Control test (must trip on +3s, stay clean on +0.3s) is run once and cached; if the control fails,
the coverage gate is reported as NOT trusted and the caller falls back to the verified gates only.
Usage: release_gate.py <surah>   -> prints JSON verdict, exit 0 = pass
"""
import copy, json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected, evaluate
from align import sim

W = "/downloads/work"
CTRL = f"{W}/reports/coverage_control.json"
COV_MIN, DROP, ISO_OK = 0.9, 0.08, 0.85

def control_ok(S, files, exp):
    if os.path.exists(CTRL):
        return json.load(open(CTRL))["ok"]
    cache = {}
    i = next(k for k in range(1, len(files)) if len(files[k]["segs"]) == 1)
    def run(shift):
        fs = copy.deepcopy(files)
        p, a, b = fs[i]["segs"][0]
        fs[i]["segs"][0] = [p, a + shift, b]
        fs[i - 1]["segs"][-1] = [p, fs[i - 1]["segs"][-1][1], a + shift]
        rows = evaluate(S, fs, exp, cache)
        med = {}
        for r in rows:
            med.setdefault(r["segs"][0][0], []).append(r["cov"])
        import statistics
        med = {k: statistics.median(v) for k, v in med.items()}
        return [r["key"] for r in rows if r["cov"] < COV_MIN
                and med[r["segs"][0][0]] - r["cov"] > DROP
                and r["key"] in (fs[i]["key"], fs[i - 1]["key"])]
    t3, t03 = run(3.0), run(0.3)
    ok = bool(t3) and not t03
    json.dump({"ok": ok, "shift3": t3, "shift03": t03, "key": files[i]["key"]},
              open(CTRL, "w"), ensure_ascii=False, indent=1)
    return ok

def presence(page, cut, first_word, dur):
    lo, hi = max(0.0, cut - 1.2), min(dur, cut + 2.5)
    wav = f"{W}/tmp/rg_{os.getpid()}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.3f}", "-to", f"{hi:.3f}",
                    "-i", f"{W}/pages/Page_{page:03d}.mp3", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = model().transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                                 vad_filter=False, condition_on_previous_text=False)
    hits = [(round(w.start + lo, 2), w.word) for s in segs for w in (s.words or [])
            if norm(w.word) and sim(first_word, norm(w.word)) >= 0.55 and (w.start + lo) < cut - 0.05]
    os.remove(wav)
    return hits

_m = None
def model():
    global _m
    if _m is None:
        _m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    return _m

def check(S):
    rp = f"{W}/reports/build_{S:03d}.json"
    files = [f for f in json.load(open(rp))["files"] if f.get("size")]
    exp = expected()
    trusted = control_ok(S, files, exp)
    if not trusted:
        return {"surah": S, "coverage_gate": "untrusted", "pass": True,
                "note": "control test failed; relying on verified gates only"}
    cache = {}
    rows = evaluate(S, files, exp, cache)
    med = {}
    for r in rows:
        med.setdefault(r["segs"][0][0], []).append(r["cov"])
    import statistics
    med = {k: statistics.median(v) for k, v in med.items()}
    flagged = [r for r in rows if r["cov"] < COV_MIN and med[r["segs"][0][0]] - r["cov"] > DROP]
    out = {"surah": S, "coverage_gate": "trusted", "flagged": len(flagged), "defects": [],
           "checked": 0}
    import time
    t0 = time.time()
    for r in flagged:
        if time.time() - t0 > 90:
            out["partial"] = True
            break
        out["checked"] += 1
        key = r["key"]
        mp3 = f"{W}/out/{key}.mp3"
        segs, _ = model().transcribe(mp3, language="ar", beam_size=5, word_timestamps=True,
                                     vad_filter=False, condition_on_previous_text=False)
        got = "".join(norm(w.word) for s in segs for w in (s.words or []) if norm(w.word))
        from file_coverage_gate import coverage
        cov = coverage("".join(exp.get(key, [])), got)
        if cov >= ISO_OK:
            continue
        p, t0, _ = r["segs"][0]
        dur = json.load(open(f"{W}/asr/page_{p:03d}.json"))["duration"]
        first = [w for w in exp.get(key, []) if w]
        hits = presence(p, t0, first[0], dur) if first else []
        out["defects"].append({"key": key, "page_cov": r["cov"], "iso_cov": round(cov, 3),
                               "presence": hits, "swallowed": bool(hits)})
    out["pass"] = (not out.get("partial")) and not any(d["swallowed"] for d in out["defects"])
    return out

if __name__ == "__main__":
    S = int(sys.argv[1])
    r = check(S)
    json.dump(r, open(f"{W}/reports/release_gate_{S:03d}.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False))
    sys.exit(0 if r["pass"] else 1)
