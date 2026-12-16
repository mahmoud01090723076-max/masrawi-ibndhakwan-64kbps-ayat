import json, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
a = json.load(open(f"{W}/asr/page_099.json"))
print("dur", a["duration"])
for w in a["words"]:
    if 58 <= w["start"] <= 90:
        print(f"{w['start']:7.2f} {w['end']:7.2f} {w['w']}")
al = json.load(open(f"{W}/aligned/page_099.json"))
print("items:", [(i["key"], i["matched"], i["words_n"], i["first_t"], i["last_t"]) for i in al["items"] if i["key"] in ("004128", "004129", "004130", "004131")])
print("gap report:", json.load(open(f"{W}/asr/page_099.json")).get("gap_report"))
