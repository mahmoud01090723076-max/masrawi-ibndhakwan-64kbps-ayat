#!/usr/bin/env python3
"""Whole-file text coverage gate (letter-level, tolerant of whisper merges).
For every released file: expected letter string vs the page ASR letters that fall inside the
file's own time range. A word swallowed by the previous file is outside the range -> coverage drops.
Usage: file_coverage_gate.py <surah> [<surah> ...] [--thresh=0.9] [--control]
"""
import json, os, sys
from difflib import SequenceMatcher
sys.path.insert(0, "/downloads/work")
from qtext_build import norm

W = "/downloads/work"

def expected():
    d = {}
    for f in sorted(os.listdir(f"{W}/exp")):
        if f.startswith("page_"):
            for it in json.load(open(f"{W}/exp/{f}"))["items"]:
                d.setdefault(it["key"], []).extend([w["norm"] for w in it["words"]])
    return d

def chunk_coverage(want, got, n=4):
    """Coverage per quarter of the expected text (long ayahs dilute whole-text coverage)."""
    if not want:
        return [1.0]
    size = max(1, len(want) // n)
    out = []
    for k in range(0, len(want), size):
        part = want[k:k + size]
        out.append(coverage(part, got))
    return out


def coverage(want, got):
    if not want:
        return 1.0
    if not got:
        return 0.0
    sm = SequenceMatcher(None, want, got, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(want)

def file_letters(f, asr_cache):
    """Concatenate normalized ASR letters for words inside the file's time ranges."""
    out = []
    for (p, t0, t1) in f["segs"]:
        words = asr_cache.setdefault(p, [{"n": norm(w["w"]), "s": w["start"], "e": w["end"]}
                                         for w in json.load(open(f"{W}/asr/page_{p:03d}.json"))["words"]])
        out.append("".join(w["n"] for w in words if w["n"] and w["e"] > t0 + 0.02 and w["s"] < t1 - 0.02))
    return "".join(out)

def evaluate(S, files, exp, asr_cache):
    rows = []
    for f in files:
        want = "".join(exp.get(f["key"], []))
        got = file_letters(f, asr_cache)
        chunks = chunk_coverage(want, got)
        rows.append({"key": f["key"], "cov": round(coverage(want, got), 3),
                     "min_chunk": round(min(chunks), 3), "chunks": [round(c, 2) for c in chunks],
                     "want_n": len(want), "got_n": len(got), "segs": f["segs"]})
    return rows

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    thresh = float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--thresh=")), "0.9"))
    control = "--control" in sys.argv
    exp = expected()
    allrows = []
    for S in [int(a) for a in args]:
        rp = f"{W}/reports/build_{S:03d}.json"
        if not os.path.exists(rp):
            continue
        files = [f for f in json.load(open(rp))["files"] if f.get("size")]
        cache = {}
        rows = evaluate(S, files, exp, cache)
        for r in rows:
            r["surah"] = S
        allrows += rows
        by_page = {}
        for r in rows:
            by_page.setdefault(r["segs"][0][0], []).append(r["cov"])
        import statistics
        med = {p: statistics.median(v) for p, v in by_page.items()}
        for r in rows:
            r["page_med"] = round(med[r["segs"][0][0]], 3)
            r["drop"] = round(r["page_med"] - r["cov"], 3)
        medc = {}
        for r in rows:
            medc.setdefault(r["segs"][0][0], []).append(r["min_chunk"])
        medc = {p: statistics.median(v) for p, v in medc.items()}
        for r in rows:
            r["chunk_drop"] = round(medc[r["segs"][0][0]] - r["min_chunk"], 3)
        low = [r for r in rows if (r["cov"] < thresh and r["drop"] > 0.08)
               or r["chunk_drop"] > 0.08]
        print(json.dumps({"surah": S, "files": len(rows), "below": len(low),
                          "worst": sorted(rows, key=lambda x: -x["chunk_drop"])[:4]}, ensure_ascii=False))
        if control:
            import copy
            # +3s shift on one boundary: move file i's start later (previous file keeps the word)
            i = next(k for k in range(1, len(files)) if len(files[k]["segs"]) == 1)
            fs = copy.deepcopy(files)
            p, a, b = fs[i]["segs"][0]
            if len(fs[i]["segs"]) == 1:
                fs[i]["segs"][0] = [p, a + 3.0, b]
                fs[i - 1]["segs"][-1] = [p, fs[i - 1]["segs"][-1][1], a + 3.0]
                r3 = evaluate(S, fs, exp, cache)
                m3 = {}
                for x in r3:
                    m3.setdefault(x["segs"][0][0], []).append(x["cov"])
                import statistics as st
                hit3 = [x for x in r3 if x["cov"] < st.median(m3[x["segs"][0][0]]) - 0.08
                        and x["key"] in (fs[i]["key"], fs[i - 1]["key"])]
                print("  control +3s:", "TRIPPED" if hit3 else "MISSED", [x["key"] for x in hit3],
                      [x["cov"] for x in hit3])
            fs2 = copy.deepcopy(files)
            p, a, b = fs2[i]["segs"][0]
            if len(fs2[i]["segs"]) == 1:
                fs2[i]["segs"][0] = [p, a + 0.3, b]
                fs2[i - 1]["segs"][-1] = [p, fs2[i - 1]["segs"][-1][1], a + 0.3]
                r03 = evaluate(S, fs2, exp, cache)
                m03 = {}
                for x in r03:
                    m03.setdefault(x["segs"][0][0], []).append(x["cov"])
                hit03 = [x for x in r03 if x["cov"] < st.median(m03[x["segs"][0][0]]) - 0.08
                         and x["key"] in (fs2[i]["key"], fs2[i - 1]["key"])]
                print("  control +0.3s:", "TRIPPED(false)" if hit03 else "clean", [x["key"] for x in hit03],
                      [x["cov"] for x in hit03])
    json.dump(allrows, open(f"{W}/reports/file_coverage.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
