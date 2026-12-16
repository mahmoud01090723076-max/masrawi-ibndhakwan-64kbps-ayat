import json, sys
sys.path.insert(0, "/downloads/work")
from align import sim
from qtext_build import norm
a = json.load(open("/downloads/work/asr/page_001.json"))
for w in a["words"]:
    print(round(w["start"], 2), round(w["end"], 2), w["w"], round(w["p"], 2))
print("norms:", [(x, norm(x)) for x in ["اهدنا", "الصراط", "المستقيم"]])
for e in ["اهدنا", "الصراط"]:
    for x in ["إهد", "نصراف", "المستقيم"]:
        print(e, x, round(sim(norm(e), norm(x)), 2))
