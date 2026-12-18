import json, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
sp = json.load(open(f"{W}/exp/_surah_pages.json"))["5"]
for p in sp:
    al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
    bad = [(i["key"], i["matched"], i["words_n"], i["first_t"]) for i in al["items"] if i["matched"] == 0]
    if bad:
        print("page", p, bad)
        print("   all:", [(i["key"], i["matched"], i["words_n"]) for i in al["items"]])
