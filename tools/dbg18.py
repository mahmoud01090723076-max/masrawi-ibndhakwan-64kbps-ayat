import json, sys
sys.path.insert(0, "/downloads/work")
from qtext_build import norm
W = "/downloads/work"
rep = json.load(open(f"{W}/reports/build_004.json"))
f = next(x for x in rep["files"] if x["key"] == "004130")
print("file:", {k: f[k] for k in ("key", "dur", "recall", "matched", "words_n", "segs")})
exp = json.load(open(f"{W}/reports/verify_iso_004.json"))
print("iso:", json.dumps([x for x in exp["results"] if x["key"] in ("004130", "004047")], ensure_ascii=False))
# expected text
items = []
for p in (f["segs"][0][0],):
    for it in json.load(open(f"{W}/exp/page_{p:03d}.json"))["items"]:
        if it["key"] == "004130":
            items += [w["raw"] for w in it["words"]]
print("expected words:", len(items), items[:6], "...", items[-3:])
al = json.load(open(f"{W}/aligned/page_{f['segs'][0][0]:03d}.json"))
print("aligned item:", [x for x in al["items"] if x["key"] == "004130"])
