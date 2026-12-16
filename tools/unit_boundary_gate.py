#!/usr/bin/env python3
"""Unit-boundary gate for every file boundary inside a page.
Rule (semantic, per main's spec): the first 3 expected words of the NEW unit must appear in order
at/after its boundary. If that ordered sequence starts clearly BEFORE the boundary (>0.35s), the
opening words were swallowed by the previous file -> defect.
Usage: unit_boundary_gate.py <surah> [<surah> ...]
"""
import json, os, sys
sys.path.insert(0, "/downloads/work")
from align import sim

W = "/downloads/work"
TOL = 0.35
SEQ = 3

def expected():
    d = {}
    for f in sorted(os.listdir(f"{W}/exp")):
        if f.startswith("page_"):
            for it in json.load(open(f"{W}/exp/{f}"))["items"]:
                d.setdefault(it["key"], []).extend([w["norm"] for w in it["words"]])
    return d

def find_seq(words, want, lo, hi):
    """Return start time of the first in-order occurrence of want[:SEQ] within [lo,hi]."""
    want = [w for w in want if w][:SEQ]
    if not want:
        return None
    for i in range(len(words)):
        if words[i]["end"] < lo:
            continue
        if words[i]["start"] > hi:
            break
        j, k = 0, i
        while j < len(want) and k < len(words) and words[k]["start"] <= hi + 1.0:
            if sim(want[j], words[k]["norm"]) >= 0.5:
                j += 1
            k += 1
        if j >= max(2, len(want) - 1):
            return words[i]["start"]
    return None

def main(surahs):
    exp = expected()
    out = []
    for S in surahs:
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
                continue  # page break: previous file ends at page end by construction
            words = json.load(open(f"{W}/asr/page_{pb:03d}.json"))["words"]
            words = [{"norm": w["w"], "start": w["start"], "end": w["end"]} for w in words]
            from qtext_build import norm
            for w in words:
                w["norm"] = norm(w["norm"])
            t = sb
            st = find_seq(words, exp.get(b["key"], []), t - 3.0, t + 3.0)
            verdict = "unknown"
            if st is not None:
                verdict = "defect" if st < t - TOL else "ok"
            out.append({"surah": S, "prev": a["key"], "key": b["key"], "page": pb,
                        "boundary": round(t, 2), "seq_start": None if st is None else round(st, 2),
                        "verdict": verdict})
    bad = [r for r in out if r["verdict"] == "defect"]
    unk = [r for r in out if r["verdict"] == "unknown"]
    json.dump(out, open(f"{W}/reports/unit_boundary_{'_'.join(map(str, surahs))}.json", "w"),
              ensure_ascii=False, indent=1)
    print(json.dumps({"boundaries": len(out), "defects": len(bad), "unknown": len(unk),
                      "bad": [(r["key"], r["page"], r["boundary"], r["seq_start"]) for r in bad][:10],
                      "unk": [(r["key"], r["boundary"]) for r in unk][:8]}, ensure_ascii=False))

if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
