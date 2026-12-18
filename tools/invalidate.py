import json, os, sys
sys.path.insert(0, "/downloads/work")
import build_surah as B

W = "/downloads/work"
S = int(sys.argv[1])
rep_path = f"{W}/reports/build_{S:03d}.json"
rep = json.load(open(rep_path))
files, blocked = B.resolve_files(S)
cur = {f["key"]: [[p, round(a, 3), round(b, 3)] for p, a, b in f["segs"]] for f in files}
keep, drop = [], []
for f in rep["files"]:
    c = cur.get(f["key"])
    old = [[p, round(a, 3), round(b, 3)] for p, a, b in f.get("segs", [])]
    if c is None or c != old:
        drop.append(f["key"])
        p = f"{W}/out/{f['key']}.mp3"
        if os.path.exists(p):
            os.remove(p)
    else:
        keep.append(f)
rep["files"] = keep
rep["pending"] = []
json.dump(rep, open(rep_path, "w"), ensure_ascii=False, indent=1)
print(json.dumps({"surah": S, "kept": len(keep), "dropped": len(drop), "sample": drop[:8]}))
