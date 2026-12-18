import json, sys
sys.path.insert(0, "/downloads/work")
from qtext_build import norm
W = "/downloads/work"
al = json.load(open(f"{W}/aligned/page_077.json"))
print("items:", [(i["key"], i["matched"], i["words_n"], i["first_t"], i["recall"]) for i in al["items"]])
a = json.load(open(f"{W}/asr/page_077.json"))
print("asr head:", [(round(w["start"], 1), w["w"]) for w in a["words"][:14]])
exp = json.load(open(f"{W}/exp/page_077.json"))
print("exp head:", [(i["key"], [w["norm"] for w in i["words"]][:5]) for i in exp["items"][:4]])
print("page76 items:", [(i["key"], i["last_t"]) for i in json.load(open(f"{W}/aligned/page_076.json"))["items"][-2:]])
