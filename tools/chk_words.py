import json, glob
from collections import Counter
ct = Counter()
empty = []
for s in range(1, 115):
    d = json.load(open(f"/downloads/work/qsurah/{s:03d}.json"))
    for v in d["verses"]:
        for w in v.get("words", []):
            ct[w.get("char_type_name")] += 1
            if w.get("char_type_name") != "end":
                pass
print("char types:", ct)
# how many exp words have empty norm
bad = []
for f in sorted(glob.glob("/downloads/work/exp/page_*.json")):
    d = json.load(open(f))
    for it in d["items"]:
        for i, w in enumerate(it["words"]):
            if not w["norm"]:
                bad.append((d["page"], it["key"], i, w["raw"], len(it["words"])))
print("empty-norm exp words:", len(bad))
print(bad[:10])
