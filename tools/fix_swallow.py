import json, os, sys
sys.path.insert(0, "/downloads/work")
import page_start_gate as P

W = "/downloads/work"
S = 2
# key -> time where the ayah's first word is actually heard (from precheck6)
fixes = {"002153": 187.29, "002223": 144.63}
rep_path = f"{W}/reports/build_{S:03d}.json"
rep = json.load(open(rep_path))
files = rep["files"]
out = []
for key, t_word in fixes.items():
    i = next(k for k, f in enumerate(files) if f["key"] == key)
    cur = files[i]
    prev = files[i - 1]
    new_start = max(0.0, t_word - 0.30)
    p, a, b = cur["segs"][0]
    cur_segs = [(p, new_start, b)] + [tuple(x) for x in cur["segs"][1:]]
    prev_segs = [tuple(x) for x in prev["segs"]]
    pp, pa, pb = prev_segs[-1]
    prev_segs[-1] = (pp, pa, new_start)
    P.rebuild_key(S, prev["key"], prev_segs)
    P.rebuild_key(S, key, cur_segs)
    out.append({"key": key, "prev": prev["key"], "new_start": round(new_start, 2)})
print(json.dumps({"fixed": out}, ensure_ascii=False))
