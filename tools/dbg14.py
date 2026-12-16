import json, sys
sys.path.insert(0, "/downloads/work")
from qtext_build import norm
W = "/downloads/work"
a = json.load(open(f"{W}/asr/page_058.json"))
print("page58 dur", a["duration"], "words", len(a["words"]))
print("last 12 words:", [(round(w["start"], 1), w["w"]) for w in a["words"][-12:]])
exp = json.load(open(f"{W}/exp/page_058.json"))
for it in exp["items"][-3:]:
    print(it["key"], [w["norm"] for w in it["words"]])
al = json.load(open(f"{W}/aligned/page_058.json"))
print("last items:", [(i["key"], i["matched"], i["last_t"]) for i in al["items"][-3:]])
