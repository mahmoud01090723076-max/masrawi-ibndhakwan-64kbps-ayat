import json, sys
sys.path.insert(0, "/downloads/work")
import page_start_gate as P
W = "/downloads/work"
S = 6
fixes = {"006067": 150.76}
rep_path = f"{W}/reports/build_{S:03d}.json"
rep = json.load(open(rep_path))
files = rep["files"]
for key, t_word in fixes.items():
    i = next(k for k, f in enumerate(files) if f["key"] == key)
    cur, prev = files[i], files[i - 1]
    ns = max(0.0, t_word - 0.30)
    p, a, b = cur["segs"][0]
    cur_segs = [(p, ns, b)] + [tuple(x) for x in cur["segs"][1:]]
    prev_segs = [tuple(x) for x in prev["segs"]]
    pp, pa, pb = prev_segs[-1]
    prev_segs[-1] = (pp, pa, ns)
    P.rebuild_key(S, prev["key"], prev_segs)
    P.rebuild_key(S, key, cur_segs)
    print("fixed", key, "->", round(ns, 2), "prev", prev["key"])
