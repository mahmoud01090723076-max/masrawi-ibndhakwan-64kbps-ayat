import json, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
from qtext_build import norm
for key, pg in (("002094", 15), ("002102", 16), ("002142", 22)):
    print("=====", key, "page", pg)
    al = json.load(open(f"{W}/aligned/page_{pg:03d}.json"))
    print(" items:", [(i["key"], i["first_t"], i["last_t"]) for i in al["items"][:3]])
    exp = json.load(open(f"{W}/exp/page_{pg:03d}.json"))
    print(" want:", [w["norm"] for w in exp["items"][0]["words"]][:6])
    a = json.load(open(f"{W}/asr/page_{pg:03d}.json"))
    print(" page asr head:", [(round(w["start"], 2), w["w"]) for w in a["words"][:6]])
    prev = json.load(open(f"{W}/asr/page_{pg-1:03d}.json"))
    print(" prev page tail:", [(round(w["start"], 2), w["w"]) for w in prev["words"][-8:]])
    print(" prev dur:", prev["duration"])
    rep = json.load(open(f"{W}/reports/build_002.json"))
    for f in rep["files"]:
        if f["key"] == key:
            print(" segs:", f["segs"], "recall", f["recall"], "dur", f["dur"])
