import json, sys, traceback
sys.path.insert(0, "/downloads/work")
from qtext_build import norm
import release as R
W = "/downloads/work"

# 1) page_lengths root cause
try:
    m = json.load(open(f"{W}/meta.json"))
    out = {}
    for f in m["files"]:
        nm = f.get("name", "")
        import re
        mm = re.match(r"Page_(\d+)\.mp3$", nm)
        if mm:
            out[int(mm.group(1))] = float(f["length"])
    print("direct page_lengths ok:", len(out))
except Exception as e:
    print("EXC:", repr(e))
    traceback.print_exc()
print("R.page_lengths():", len(R.page_lengths()))

# 2) sanity: leading words vs previous ayah tail on a few pages
exp = {}
for fn in sorted(__import__("os").listdir(f"{W}/exp")):
    if fn.startswith("page_"):
        for it in json.load(open(f"{W}/exp/{fn}"))["items"]:
            exp.setdefault(it["key"], []).extend([w["norm"] for w in it["words"]])
for p in (3, 7, 21, 33):
    al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
    a = json.load(open(f"{W}/asr/page_{p:03d}.json"))
    t0 = al["items"][0]["first_t"]
    lead = [(round(w["start"], 2), w["w"]) for w in a["words"] if t0 is not None and w["end"] <= t0 + 0.05]
    prev = json.load(open(f"{W}/aligned/page_{p-1:03d}.json"))["items"][-1]["key"]
    print(f"p{p} first={al['items'][0]['key']} t0={t0} lead={lead[:4]} prevtail={exp[prev][-4:]}")
