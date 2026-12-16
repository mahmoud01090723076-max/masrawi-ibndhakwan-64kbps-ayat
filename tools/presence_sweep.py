#!/usr/bin/env python3
"""Sweep the presence gate over every unit boundary of a surah (budget + resume).
Usage: presence_sweep.py <surah> [budget_s]
"""
import json, os, sys, time
sys.path.insert(0, "/downloads/work")
import release_gate as RG
from file_coverage_gate import expected

W = "/downloads/work"

def main(S, budget=95.0):
    exp = expected()
    files = [f for f in json.load(open(f"{W}/reports/build_{S:03d}.json"))["files"] if f.get("size")]
    outp = f"{W}/reports/presence_{S:03d}.json"
    done = json.load(open(outp)) if os.path.exists(outp) else {}
    t0 = time.time()
    n = 0
    for i in range(1, len(files)):
        cur = files[i]
        if cur["key"] in done:
            continue
        if time.time() - t0 > budget:
            break
        p, cut, _ = cur["segs"][0]
        dur = json.load(open(f"{W}/asr/page_{p:03d}.json"))["duration"]
        first = [w for w in exp.get(cur["key"], []) if w]
        prev_tail = [w for w in exp.get(files[i - 1]["key"], []) if w][-3:]
        hits = RG.presence(p, cut, first, dur, prev_tail) if first else []
        done[cur["key"]] = {"page": p, "cut": round(cut, 2), "hits": hits}
        n += 1
        if n % 10 == 0:
            json.dump(done, open(outp, "w"), ensure_ascii=False)
    json.dump(done, open(outp, "w"), ensure_ascii=False)
    bad = [k for k, v in done.items() if v["hits"]]
    print(json.dumps({"surah": S, "checked": len(done), "total": len(files) - 1,
                      "swallowed": len(bad), "keys": bad[:10]}, ensure_ascii=False))

if __name__ == "__main__":
    main(int(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 95.0)
