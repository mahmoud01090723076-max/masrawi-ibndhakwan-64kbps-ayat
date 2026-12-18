#!/usr/bin/env python3
"""Boundary gate using the page alignment's own assignment (context-aware, no single-word guessing).
For every unit boundary: the new unit's FIRST MATCHED word must not start more than 0.30s before
its boundary (i.e. its opening words must not sit inside the previous file).
Usage: align_boundary_gate.py <surah> [<surah> ...]
"""
import json, os, sys
sys.path.insert(0, "/downloads/work")

W = "/downloads/work"
TOL = 0.30

def main(surahs):
    out = []
    for S in surahs:
        rp = f"{W}/reports/build_{S:03d}.json"
        if not os.path.exists(rp):
            continue
        files = json.load(open(rp))["files"]
        for i in range(len(files) - 1):
            a, b = files[i], files[i + 1]
            pa, _, ea = a["segs"][-1]
            pb, sb, _ = b["segs"][0]
            al = json.load(open(f"{W}/aligned/page_{pb:03d}.json"))
            it = next((x for x in al["items"] if x["key"] == b["key"]), None)
            if it is None or it["first_t"] is None:
                out.append({"key": b["key"], "page": pb, "t": sb, "verdict": "unknown"})
                continue
            lead = it["first_t"] - sb
            out.append({"key": b["key"], "page": pb, "t": round(sb, 2),
                        "first_t": round(it["first_t"], 2), "lead": round(lead, 2),
                        "verdict": "defect" if lead < -TOL else "ok"})
    bad = [r for r in out if r["verdict"] == "defect"]
    unk = [r for r in out if r["verdict"] == "unknown"]
    print(json.dumps({"boundaries": len(out), "defects": len(bad), "unknown": len(unk),
                      "bad": [(r["key"], r["page"], r["t"], r["first_t"], r["lead"]) for r in bad][:12],
                      "unk": [(r["key"], r["page"]) for r in unk][:8]}, ensure_ascii=False))
    json.dump(out, open(f"{W}/reports/align_boundary_{'_'.join(map(str, surahs))}.json", "w"),
              ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
