import json, os, subprocess, sys
sys.path.insert(0, "/downloads/work")
W = "/downloads/work"
err = json.load(open(f"{W}/pagerr.json")) if os.path.exists(f"{W}/pagerr.json") else {}
applied = []
for key, page in err.items():
    for p in range(1, 605):
        f = f"{W}/exp/page_{p:03d}.json"
        if not os.path.exists(f) or p == page:
            continue
        rec = json.load(open(f))
        hit = [i for i in rec["items"] if i["key"] == key]
        if not hit:
            continue
        it = hit[0]
        rec["items"] = [i for i in rec["items"] if i["key"] != key]
        json.dump(rec, open(f, "w"), ensure_ascii=False, indent=1)
        dst = json.load(open(f"{W}/exp/page_{page:03d}.json"))
        if dst["items"] and dst["items"][0]["key"] == key:
            dst["items"][0]["words"] = it["words"] + dst["items"][0]["words"]
        else:
            dst["items"].insert(0, it)
        json.dump(dst, open(f"{W}/exp/page_{page:03d}.json", "w"), ensure_ascii=False, indent=1)
        applied.append((key, p, page))
        for q in (p, page):
            af = f"{W}/aligned/page_{q:03d}.json"
            if os.path.exists(af):
                os.remove(af)
print("applied", applied)
if applied:
    ps = sorted({q for _, a, b in applied for q in (a, b)})
    r = subprocess.run([sys.executable, f"{W}/align.py", str(min(ps)), str(max(ps))],
                       cwd=W, capture_output=True, text=True)
    print("align", r.stdout.strip()[:200], r.stderr.strip()[:200])
import build_surah as B
for S in (3, 4):
    f, b = B.resolve_files(S)
    print("surah", S, len(f), "blocked", [x["key"] for x in b])
