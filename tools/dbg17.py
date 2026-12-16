import json
W = "/downloads/work"
words = []
for s in range(1, 115):
    d = json.load(open(f"{W}/qsurah/{s:03d}.json"))
    for v in d["verses"]:
        sk, ak = v["verse_key"].split(":")
        for w in v.get("words", []):
            if w.get("char_type_name") == "end":
                continue
            words.append((int(w["page_number"]), int(sk), int(ak), w["text_uthmani"]))
pg = [x for x in words if x[0] == 77]
print("page77 count", len(pg))
for x in pg[:8]:
    print(x[1], x[2], x[3])
print("...")
print("verse 4:1 total words:", sum(1 for x in words if x[1] == 4 and x[2] == 1))
print("4:1 on p77:", sum(1 for x in words if x[1] == 4 and x[2] == 1 and x[0] == 77))
print("4:1 pages:", sorted({x[0] for x in words if x[1] == 4 and x[2] == 1}))
