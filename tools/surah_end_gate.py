#!/usr/bin/env python3
"""Surah-end gate: the next surah's basmala must not be inside the last file of a surah.
Uses page alignment (no ASR): basmala item's first matched word time vs the last file's end.
Usage: surah_end_gate.py <surah> [<surah> ...]
"""
import json, os, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"

def main(surahs):
    rows = []
    for S in surahs:
        rp = f"{W}/reports/build_{S:03d}.json"
        if not os.path.exists(rp):
            continue
        files = [f for f in json.load(open(rp))["files"] if f.get("size")]
        if not files:
            continue
        last = files[-1]
        p, t0, t1 = last["segs"][-1]
        al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
        keys = [i["key"] for i in al["items"]]
        nxt = f"{S + 1:03d}000"
        if S == 114 or nxt not in keys:
            rows.append({"surah": S, "last": last["key"], "page": p, "end": round(t1, 2),
                         "verdict": "n/a"})
            continue
        b = al["items"][keys.index(nxt)]
        bstart = b["first_t"]
        bad = bstart is not None and bstart < t1 - 0.35
        rows.append({"surah": S, "last": last["key"], "page": p, "end": round(t1, 2),
                     "basmala_t": None if bstart is None else round(bstart, 2),
                     "verdict": "defect" if bad else ("ok" if bstart is not None else "unknown")})
    json.dump(rows, open(f"{W}/reports/surah_end.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"checked": len(rows),
                      "defects": [r for r in rows if r["verdict"] == "defect"],
                      "unknown": [r["surah"] for r in rows if r["verdict"] == "unknown"],
                      "ok": [r["surah"] for r in rows if r["verdict"] == "ok"]}, ensure_ascii=False))

if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
