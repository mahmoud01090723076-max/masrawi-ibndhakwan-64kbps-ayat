#!/usr/bin/env python3
"""Fix wrong word->page assignments from quran.com data.
If the first/last item of a page has zero matched words, move that verse's fragment to the
neighbouring page (where the audio actually is) and record the correction in pagerr.json.
Usage: fix_page_assign.py <p0> <p1>
"""
import json, os, subprocess, sys

W = "/downloads/work"
PAGERR = f"{W}/pagerr.json"

def load(p):
    return json.load(open(f"{W}/exp/page_{p:03d}.json"))

def save(rec):
    json.dump(rec, open(f"{W}/exp/page_{rec['page']:03d}.json", "w"), ensure_ascii=False, indent=1)

def main(p0, p1):
    err = json.load(open(PAGERR)) if os.path.exists(PAGERR) else {}
    moved = []
    for p in range(p0, p1 + 1):
        af = f"{W}/aligned/page_{p:03d}.json"
        if not os.path.exists(af):
            continue
        al = json.load(open(af))
        items = al["items"]
        if not items:
            continue
        # last item unmatched -> move to next page
        if items[-1]["matched"] == 0 and p + 1 <= 604:
            rec = load(p); nxt = load(p + 1)
            it = rec["items"].pop()
            if nxt["items"] and nxt["items"][0]["key"] == it["key"]:
                nxt["items"][0]["words"] = it["words"] + nxt["items"][0]["words"]
            else:
                nxt["items"].insert(0, it)
            save(rec); save(nxt)
            err[it["key"]] = p + 1
            moved.append((it["key"], p, p + 1))
            for q in (p, p + 1):
                f = f"{W}/aligned/page_{q:03d}.json"
                if os.path.exists(f):
                    os.remove(f)
        # first item unmatched -> move to previous page
        elif items[0]["matched"] == 0 and p - 1 >= 1:
            rec = load(p); prv = load(p - 1)
            it = rec["items"].pop(0)
            if prv["items"] and prv["items"][-1]["key"] == it["key"]:
                prv["items"][-1]["words"] += it["words"]
            else:
                prv["items"].append(it)
            save(rec); save(prv)
            err[it["key"]] = p - 1
            moved.append((it["key"], p, p - 1))
            for q in (p, p - 1):
                f = f"{W}/aligned/page_{q:03d}.json"
                if os.path.exists(f):
                    os.remove(f)
    json.dump(err, open(PAGERR, "w"), indent=1)
    if moved:
        ps = sorted({q for _, a, b in moved for q in (a, b)})
        subprocess.run([sys.executable, f"{W}/align.py", str(min(ps)), str(max(ps))],
                       cwd=W, capture_output=True, text=True)
    print(json.dumps({"moved": moved, "corrections": len(err)}, ensure_ascii=False))

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
