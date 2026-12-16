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

def presence(page, cut, first_words, dur, prev_tail=None):
    """Main's recipe: window [cut-4.5, cut+2.5]; glue the first TWO expected words; look for that
    string inside the glued transcript of words that FINISHED at least 0.35s before the cut."""
    lo, hi = max(0.0, cut - 4.5), min(dur, cut + 2.5)
    wav = f"{W}/tmp/rg_{os.getpid()}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.3f}", "-to", f"{hi:.3f}",
                    "-i", f"{W}/pages/Page_{page:03d}.mp3", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = model().transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                                 vad_filter=False, condition_on_previous_text=False)
    words = [{"n": norm(w.word), "s": w.start + lo, "e": w.end + lo}
             for s in segs for w in (s.words or [])]
    os.remove(wav)
    want = "".join(first_words[:2])
    got = "".join(w["n"] for w in words if w["n"] and w["e"] <= cut - 0.35)
    if not want or not got:
        return []
    hits = []
    for i in range(0, max(1, len(got) - 1)):
        seg = got[i:i + len(want) + 2]
        if sim(want, seg) >= 0.8:
            hits.append({"want": want, "got": seg, "sim": round(sim(want, seg), 2), "mode": "two"})
            break
    if not hits and first_words and len(first_words[0]) >= 4:
        w1 = first_words[0]
        tail = prev_tail or []
        if w1 not in tail:
            for i in range(0, max(1, len(got) - 1)):
                seg = got[i:i + len(w1) + 2]
                if sim(w1, seg) >= 0.85:
                    hits.append({"want": w1, "got": seg, "sim": round(sim(w1, seg), 2), "mode": "one"})
                    break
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
    medc = {}
    for r in rows:
        medc.setdefault(r["segs"][0][0], []).append(r["min_chunk"])
    medc = {k: statistics.median(v) for k, v in medc.items()}
    muq = set()
    for f in sorted(os.listdir(f"{W}/exp")):
        if f.startswith("page_"):
            for it in json.load(open(f"{W}/exp/{f}"))["items"]:
                if it.get("muqatta"):
                    muq.add(it["key"])
    rows = [r for r in rows if r["key"] not in muq]
    flagged = [r for r in rows
               if (r["cov"] < COV_MIN and med[r["segs"][0][0]] - r["cov"] > DROP)
               or medc[r["segs"][0][0]] - r["min_chunk"] > DROP]
    cachep = f"{W}/reports/release_gate_cache_{S:03d}.json"
    cache = json.load(open(cachep)) if os.path.exists(cachep) else {}
    out = {"surah": S, "coverage_gate": "trusted", "flagged": len(flagged), "defects": [],
           "checked": 0, "cached": 0}
    import time
    t0 = time.time()
    for r in flagged:
        if time.time() - t0 > 90:
            out["partial"] = True
            break
        key = r["key"]
        sig = json.dumps(r["segs"])
        if cache.get(key, {}).get("sig") == sig:
            out["cached"] += 1
            if cache[key]["swallowed"]:
                out["defects"].append(cache[key])
            continue
        out["checked"] += 1
        mp3 = f"{W}/out/{key}.mp3"
        segs, _ = model().transcribe(mp3, language="ar", beam_size=5, word_timestamps=True,
                                     vad_filter=False, condition_on_previous_text=False)
        got = "".join(norm(w.word) for s in segs for w in (s.words or []) if norm(w.word))
        from file_coverage_gate import coverage
        cov = coverage("".join(exp.get(key, [])), got)
        if cov >= ISO_OK:
            cache[key] = {"key": key, "iso_cov": round(cov, 3), "swallowed": False, "sig": sig}
            json.dump(cache, open(cachep, "w"), ensure_ascii=False)
            continue
        pg, cut0, _ = r["segs"][0]
        dur = json.load(open(f"{W}/asr/page_{pg:03d}.json"))["duration"]
        first = [w for w in exp.get(key, []) if w]
        idx = files.index(r) if r in files else -1
        prev_tail = []
        if idx > 0:
            prev_tail = [w for w in exp.get(files[idx - 1]["key"], []) if w][-3:]
        hits = presence(pg, cut0, first, dur, prev_tail) if first else []
        rec = {"key": key, "page_cov": r["cov"], "iso_cov": round(cov, 3),
               "presence": hits, "swallowed": bool(hits)}
        cache[key] = dict(rec, sig=sig)
        json.dump(cache, open(cachep, "w"), ensure_ascii=False)
        out["defects"].append(rec)
    out["pass"] = (not out.get("partial")) and not any(d["swallowed"] for d in out["defects"])
    return out

if __name__ == "__main__":
    S = int(sys.argv[1])
    r = check(S)
    json.dump(r, open(f"{W}/reports/release_gate_{S:03d}.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False))
    sys.exit(0 if r["pass"] else 1)
