import json
W = "/downloads/work"
a = json.load(open(f"{W}/asr/page_007.json"))
print("dur", a["duration"], "words", len(a["words"]))
for w in a["words"]:
    if 95 <= w["start"] <= 145:
        print(f"{w['start']:7.2f} {w['end']:7.2f} {w['w']:18s} {w['p']:.2f}")
exp = json.load(open(f"{W}/exp/page_007.json"))
for it in exp["items"]:
    print(it["key"], len(it["words"]), " ".join(w["raw"] for w in it["words"])[:120])
