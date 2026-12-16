import json, sys
sys.path.insert(0, "/downloads/work")
import release_gate as RG
from file_coverage_gate import expected

W = "/downloads/work"
S = 2
exp = expected()
files = [f for f in json.load(open(f"{W}/reports/build_{S:03d}.json"))["files"] if f.get("size")]

# pick 6 boundaries on single-page files spread over the surah
idx = [i for i in range(1, len(files)) if len(files[i]["segs"]) == 1 and len(files[i - 1]["segs"]) == 1]
picks = [idx[len(idx) * k // 7] for k in (1, 2, 3, 4, 5, 6)]
for i in picks:
    cur = files[i]
    p, t0, _ = cur["segs"][0]
    dur = json.load(open(f"{W}/asr/page_{p:03d}.json"))["duration"]
    first = [w for w in exp.get(cur["key"], []) if w]
    prev = [w for w in exp.get(files[i-1]["key"], []) if w][-3:]
    real = RG.presence(p, t0, first, dur, prev)
    sh3 = RG.presence(p, t0 + 3.0, first, dur, prev)
    sh03 = RG.presence(p, t0 + 0.3, first, dur, prev)
    print(json.dumps({"key": cur["key"], "page": p, "cut": round(t0, 2), "first2": "".join(first[:2]),
                      "real": bool(real), "shift3": bool(sh3), "shift03": bool(sh03),
                      "detail": (sh3 or real or sh03 or [None])[0]}, ensure_ascii=False))
