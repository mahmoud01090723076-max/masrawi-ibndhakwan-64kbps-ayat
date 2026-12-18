import json, sys
W = "/downloads/work"
for p in (9, 7):
    a = json.load(open(f"{W}/asr/page_{p:03d}.json"))
    print(f"== page {p} dur={a['duration']} words={len(a['words'])}")
    for w in a["words"]:
        print(f"  {w['start']:7.2f} {w['end']:7.2f} {w['w']:20s} {w['p']:.2f}")
    exp = json.load(open(f"{W}/exp/page_{p:03d}.json"))
    print("   exp items:", [(i["key"], len(i["words"])) for i in exp["items"]])
