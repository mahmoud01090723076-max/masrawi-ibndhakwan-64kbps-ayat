import json, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
sp = json.load(open(f"{W}/exp/_surah_pages.json"))["3"]
print("surah3 pages", sp[0], "...", sp[-1], "count", len(sp))
for p in sp:
    al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
    bad = [(i["key"], i["words_n"], i["matched"], i["recall"], i["first_t"]) for i in al["items"]
           if i["matched"] == 0]
    if bad:
        print("page", p, bad)
        a = json.load(open(f"{W}/asr/page_{p:03d}.json"))
        print("  asr words:", len(a["words"]), "dur", a["duration"])
        print("  items:", [(i["key"], i["words_n"], i["matched"]) for i in al["items"]])
