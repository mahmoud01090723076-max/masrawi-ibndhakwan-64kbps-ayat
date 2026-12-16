import json, sys
sys.path.insert(0, "/downloads/work")
import align
from align import sim, norm
from qtext_build import build

n = 1
exp = build(n)
asr = json.load(open(f"/downloads/work/asr/page_{n:03d}.json"))
items = exp["items"]
E = []
for i, it in enumerate(items):
    for j, w in enumerate(it["words"]):
        E.append((i, j, w["norm"]))
A = [{"norm": norm(w["w"]), "w": w["w"], "start": w["start"], "end": w["end"]} for w in asr["words"]]
ne, na = len(E), len(A)
GAP_E, GAP_A = -0.45, -0.30
NEG = -1e9
dp = [[NEG] * (na + 1) for _ in range(ne + 1)]
bt = [[0] * (na + 1) for _ in range(ne + 1)]
dp[0][0] = 0.0
for i in range(ne + 1):
    for j in range(na + 1):
        cur = dp[i][j]
        if cur == NEG:
            continue
        if i < ne and j < na:
            s = sim(E[i][2], A[j]["norm"])
            sc = cur + (s - 0.5)
            if sc > dp[i + 1][j + 1]:
                dp[i + 1][j + 1] = sc; bt[i + 1][j + 1] = 1
        if i < ne:
            sc = cur + GAP_E
            if sc > dp[i + 1][j]:
                dp[i + 1][j] = sc; bt[i + 1][j] = 2
        if j < na:
            sc = cur + GAP_A
            if sc > dp[i][j + 1]:
                dp[i][j + 1] = sc; bt[i][j + 1] = 3
pairs = []
i, j = ne, na
while i > 0 or j > 0:
    b = bt[i][j]
    if b == 1:
        pairs.append((E[i - 1], A[j - 1]))
        i -= 1; j -= 1
    elif b == 2:
        pairs.append((E[i - 1], None)); i -= 1
    elif b == 3:
        pairs.append((None, A[j - 1])); j -= 1
    else:
        print("DEAD END at", i, j); break
pairs.reverse()
for e, a in pairs:
    k = items[e[0]]["key"] if e else "-"
    ew = e[2] if e else ""
    aw = a["norm"] if a else ""
    print(f"{k:8s} {ew:14s} {aw:14s} {round(sim(ew,aw),2) if e and a else ''}")
