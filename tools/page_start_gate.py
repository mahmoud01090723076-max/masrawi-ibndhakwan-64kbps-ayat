#!/usr/bin/env python3
"""Page-start gate (no ASR): leading ASR words on page N that match the TAIL of the ayah ending
on page N-1 mean those words are missing from every file (previous file ends at the page break,
next file starts with the following ayah).
Usage: page_start_gate.py <p0> <p1> [--fix]
"""
import json, os, sys, shutil
sys.path.insert(0, "/downloads/work")
from align import sim
import build_surah as B

W = "/downloads/work"
THRESH = 0.6

def expected():
    d = {}
    for f in sorted(os.listdir(f"{W}/exp")):
        if f.startswith("page_"):
            for it in json.load(open(f"{W}/exp/{f}"))["items"]:
                d.setdefault(it["key"], []).extend([w["norm"] for w in it["words"]])
    return d

def check(p, exp):
    al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
    a = json.load(open(f"{W}/asr/page_{p:03d}.json"))
    first = al["items"][0]
    t0 = first["first_t"]
    if t0 is None:
        return None
    lead = [w for w in a["words"] if w["end"] <= t0 + 0.05]
    prev_page = json.load(open(f"{W}/aligned/page_{p-1:03d}.json"))
    prev_key = prev_page["items"][-1]["key"]
    tail = exp.get(prev_key, [])[-8:]
    hits = []
    for w in lead:
        from qtext_build import norm
        n = norm(w["w"])
        if not n:
            continue
        if any(sim(n, e) >= THRESH for e in tail):
            hits.append((round(w["start"], 2), w["w"]))
    return {"page": p, "first_key": first["key"], "prev_key": prev_key,
            "first_t": t0, "lead": [(round(w["start"], 2), w["w"]) for w in lead],
            "hits": hits, "defect": bool(hits)}

def rebuild_key(S, key, segs):
    """Re-cut one file from explicit segs [(page,t0,t1)] and re-encode."""
    rep_path = f"{W}/reports/build_{S:03d}.json"
    rep = json.load(open(rep_path))
    rec = next(f for f in rep["files"] if f["key"] == key)
    seg_paths = []
    for j, (p, t0, t1) in enumerate(segs):
        if t1 - t0 < 0.03:
            continue
        sp = f"{W}/tmp/fx_{key}_{j}.wav"
        B.cut_wav(p, t0, t1, sp)
        seg_paths.append(sp)
    src = f"{W}/tmp/fx_{key}.wav"
    if len(seg_paths) == 1:
        shutil.move(seg_paths[0], src)
    else:
        B.concat_wavs(seg_paths, src)
        for sp in seg_paths:
            os.remove(sp)
    dst = f"{W}/out/{key}.mp3"
    m = B.loudnorm_encode(src, dst)
    rec.update({"segs": [[p, round(a, 3), round(b, 3)] for p, a, b in segs],
                "dur": round(B.dur_of(src), 4), "mp3_dur": round(B.dur_of(dst), 4),
                "size": os.path.getsize(dst), "lufs": m["lufs"], "tp": m["tp"], "lra": m["lra"]})
    os.remove(src)
    json.dump(rep, open(rep_path, "w"), ensure_ascii=False, indent=1)
    return rec

def fix(defect):
    p = defect["page"]
    exp_prev = defect["prev_key"]
    first_key = defect["first_key"]
    # boundary just before the first leading word that belongs to the previous ayah
    t_word = min(h[0] for h in defect["hits"])
    dur = 0.0
    a = json.load(open(f"{W}/asr/page_{p:03d}.json"))
    for w in a["words"]:
        if abs(w["start"] - t_word) < 0.02:
            dur = max(0.05, w["end"] - w["start"])
    t = max(0.0, t_word + 0.25 - min(0.30, 0.5 * dur))
    rep = json.load(open(f"{W}/reports/build_{S:03d}.json"))
    prev = next(f for f in rep["files"] if f["key"] == exp_prev)
    cur = next(f for f in rep["files"] if f["key"] == first_key)
    prev_segs = [tuple(x) for x in prev["segs"]] + [(p, 0.0, t)]
    cur_segs = [(p, t, cur["segs"][0][2])] + [tuple(x) for x in cur["segs"][1:]]
    rebuild_key(S, exp_prev, prev_segs)
    rebuild_key(S, first_key, cur_segs)
    return {"page": p, "prev": exp_prev, "first": first_key, "boundary": round(t, 3)}

if __name__ == "__main__":
    p0, p1 = int(sys.argv[1]), int(sys.argv[2])
    do_fix = "--fix" in sys.argv
    S = 2
    exp = expected()
    out = []
    for p in range(max(2, p0), p1 + 1):
        r = check(p, exp)
        if r and r["defect"]:
            out.append(r)
    print(json.dumps({"checked_pages": [p0, p1], "defects": len(out),
                      "detail": [(r["page"], r["first_key"], r["prev_key"], r["hits"][:3]) for r in out]},
                     ensure_ascii=False))
    json.dump(out, open(f"{W}/reports/page_start_{p0}_{p1}.json", "w"), ensure_ascii=False, indent=1)
    if do_fix and out:
        fx = [fix(r) for r in out]
        print(json.dumps({"fixed": fx}, ensure_ascii=False))
