import json, copy, sys
sys.path.insert(0, "/downloads/work")
import release as R

W = "/downloads/work"
rep = json.load(open(f"{W}/reports/build_002.json"))
files = [f for f in rep["files"] if f.get("size")]
meta = R.page_lengths()
print("meta pages:", len(meta), "page4:", meta.get(4), "page2:", meta.get(2))
al = json.load(open(f"{W}/aligned/page_004.json"))
print("page4 items:", [(i["key"], i["first_t"], i["last_t"]) for i in al["items"]], "dur", al["duration"])

# baseline blocked_sum on real files
print("baseline:", R.blocked_sum(2, files, meta))

# shave the LAST item on page 4 by 12s
fs = copy.deepcopy(files)
idx = max(i for i, f in enumerate(fs) if any(s[0] == 4 for s in f["segs"]))
f = fs[idx]
j = max(j for j, s in enumerate(f["segs"]) if s[0] == 4)
p, a, b = f["segs"][j]
f["segs"][j] = [p, a, b - 12]
f["dur"] -= 12
print("shaved file:", f["key"], "segs:", f["segs"])
print("after shave:", R.blocked_sum(2, fs, meta))
