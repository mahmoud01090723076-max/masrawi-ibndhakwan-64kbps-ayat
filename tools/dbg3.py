import json, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
for key in ("002043", "002059"):
    b = json.load(open(f"{W}/reports/build_002.json"))
    f = [x for x in b["files"] if x["key"] == key][0]
    print("==", key, "recall", f["recall"], "segs", f["segs"], "dur", f["dur"])
    print("   asr:", f["asr_text"])
    for (p, t0, t1) in f["segs"]:
        al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
        it = [x for x in al["items"] if x["key"] == key]
        print(f"   page {p} t[{t0},{t1}] item:", it)
        exp = json.load(open(f"{W}/exp/page_{p:03d}.json"))
        e = [x for x in exp["items"] if x["key"] == key]
        print("   expected:", [" ".join(w["raw"] for w in y["words"]) for y in e])
