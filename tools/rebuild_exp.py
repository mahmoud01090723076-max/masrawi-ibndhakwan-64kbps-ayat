import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
# 1) regenerate exp from source data
r = subprocess.run([sys.executable, f"{W}/qtext_build2.py"], cwd=W, capture_output=True, text=True)
print("rebuild:", r.stdout.strip(), r.stderr.strip()[:200])
# 2) re-apply recorded page corrections
err = json.load(open(f"{W}/pagerr.json")) if os.path.exists(f"{W}/pagerr.json") else {}
applied = []
for key, page in err.items():
    s = int(key[:3])
    srcs = []
    for p in range(1, 605):
        f = f"{W}/exp/page_{p:03d}.json"
        if not os.path.exists(f):
            continue
        rec = json.load(open(f))
        hit = [i for i in rec["items"] if i["key"] == key]
        if hit and p != page:
            srcs.append(p)
    for p in srcs:
        rec = json.load(open(f"{W}/exp/page_{p:03d}.json"))
        it = next(i for i in rec["items"] if i["key"] == key)
        rec["items"] = [i for i in rec["items"] if i["key"] != key]
        json.dump(rec, open(f"{W}/exp/page_{p:03d}.json", "w"), ensure_ascii=False, indent=1)
        dst = json.load(open(f"{W}/exp/page_{page:03d}.json"))
        if dst["items"] and dst["items"][0]["key"] == key:
            dst["items"][0]["words"] = it["words"] + dst["items"][0]["words"]
        else:
            dst["items"].insert(0, it)
        json.dump(dst, open(f"{W}/exp/page_{page:03d}.json", "w"), ensure_ascii=False, indent=1)
        applied.append((key, p, page))
print("applied:", applied)
# 3) drop stale aligned for affected pages and re-align
pages = sorted({q for _, a, b in applied for q in (a, b)} | {77, 76})
for q in pages:
    f = f"{W}/aligned/page_{q:03d}.json"
    if os.path.exists(f):
        os.remove(f)
r = subprocess.run([sys.executable, f"{W}/align.py", str(min(pages)), str(max(pages))],
                   cwd=W, capture_output=True, text=True)
print("align:", r.stdout.strip()[:300], r.stderr.strip()[:200])
