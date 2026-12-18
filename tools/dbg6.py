import json, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
key = "002135"
al = json.load(open(f"{W}/aligned/page_021.json"))
print("page21 items:", [(i["key"], i["first_t"], i["last_t"], i["recall"]) for i in al["items"]][:3])
a20 = json.load(open(f"{W}/asr/page_020.json"))
print("page20 last words:")
for w in a20["words"][-14:]:
    print(f"  {w['start']:7.2f} {w['end']:7.2f} {w['w']}")
exp = json.load(open(f"{W}/exp/page_021.json"))
print("p21 first item:", exp["items"][0]["key"], [w["norm"] for w in exp["items"][0]["words"]][:6])
exp20 = json.load(open(f"{W}/exp/page_020.json"))
print("p20 last items:", [(i["key"], len(i["words"])) for i in exp20["items"]][-3:])
a21 = json.load(open(f"{W}/asr/page_021.json"))
print("page21 first words:", [(w["start"], w["w"]) for w in a21["words"][:6]])
rep = json.load(open(f"{W}/reports/build_002.json"))
for f in rep["files"]:
    if f["key"] in ("002134", "002135"):
        print(f["key"], f["segs"], f["recall"], f["dur"])
