import json, sys
sys.path.insert(0, "/downloads/work")
from qtext_build import norm
W = "/downloads/work"
a = json.load(open(f"{W}/asr/page_002.json"))
for w in a["words"]:
    if 4 <= w["start"] <= 16:
        print(f"{w['start']:6.2f} {w['end']:6.2f} {w['w']:14s} {norm(w['w'])}")
exp = json.load(open(f"{W}/exp/page_002.json"))
for it in exp["items"][:4]:
    print(it["key"], [w["norm"] for w in it["words"]][:5])
