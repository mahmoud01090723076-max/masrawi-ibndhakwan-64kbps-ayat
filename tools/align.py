#!/usr/bin/env python3
"""Align page expected words to ASR words, compute item boundaries.
Output: /downloads/work/aligned/page_NNN.json
{
 page, duration, items:[{key,kind,words_n,matched,first_t,last_t,recall,asr_words,asr_text}],
 bounds:[{key, t}]   # t where this item starts in the page timeline
}
"""
import json, os, sys
from qtext_build import norm, build

W = "/downloads/work"
OUT = f"{W}/aligned"
os.makedirs(OUT, exist_ok=True)

LETTER_NAMES = {"ا": ["الف", "ألف"], "ب": ["با", "باء"], "ت": ["تا", "تاء"], "ث": ["ثا", "ثاء"],
                "ج": ["جيم"], "ح": ["حا", "حاء"], "خ": ["خا", "خاء"], "د": ["دال"], "ذ": ["ذال"],
                "ر": ["را", "راء"], "ز": ["زا", "زاي", "زاء"], "س": ["سين"], "ش": ["شين"],
                "ص": ["صاد"], "ض": ["ضاد"], "ط": ["طا", "طاء"], "ظ": ["ظا", "ظاء"],
                "ع": ["عين"], "غ": ["غين"], "ف": ["فا", "فاء"], "ق": ["قاف"], "ك": ["كاف"],
                "ل": ["لام"], "م": ["ميم"], "ن": ["نون"], "ه": ["ها", "هاء"], "و": ["واو"],
                "ي": ["يا", "ياء"]}

def lev(a, b):
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if not la:
        return lb
    if not lb:
        return la
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        ca = a[i - 1]
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != b[j - 1]))
        prev = cur
    return prev[lb]

def strip_al(s):
    for p in ("وال", "بال", "كال", "فال", "لل", "ال"):
        if s.startswith(p) and len(s) > len(p) + 1:
            return s[len(p):]
    return s

_cache = {}
def sim(a, b):
    k = (a, b)
    v = _cache.get(k)
    if v is not None:
        return v
    best = 0.0
    for x, y in ((a, b), (strip_al(a), strip_al(b)), (a, strip_al(b)), (strip_al(a), b)):
        if not x or not y:
            continue
        r = 1.0 - lev(x, y) / max(len(x), len(y))
        if r > best:
            best = r
    _cache[k] = best
    return best

def expand_muqatta(word_norm):
    """Return list of alternative spellings for a muqatta letter block."""
    letters = [c for c in word_norm]
    alts = []
    for names in (None,):
        pass
    # alternative 1: letter names joined
    parts = [LETTER_NAMES.get(c, [c])[0] for c in letters]
    alts.append("".join(parts))
    # alternative 2: as written
    alts.append(word_norm)
    return alts

def align_page(n):
    out = f"{OUT}/page_{n:03d}.json"
    if os.path.exists(out):
        return json.load(open(out))
    exp = build(n)
    asr = json.load(open(f"{W}/asr/page_{n:03d}.json"))
    items = exp["items"]
    # expected flat list
    E = []  # (item_idx, word_idx, norm, alts)
    for i, it in enumerate(items):
        for j, w in enumerate(it["words"]):
            alts = expand_muqatta(w["norm"]) if it["muqatta"] else [w["norm"]]
            E.append((i, j, w["norm"], alts))
    A = [{"w": w["w"], "norm": norm(w["w"]), "start": w["start"], "end": w["end"], "p": w["p"]}
         for w in asr["words"]]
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
                s = max(sim(x, A[j]["norm"]) for x in E[i][3])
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
    # traceback
    match = [None] * ne
    i, j = ne, na
    while i > 0 or j > 0:
        b = bt[i][j]
        if b == 1:
            s = max(sim(x, A[j - 1]["norm"]) for x in E[i - 1][3])
            if s >= 0.45:
                match[i - 1] = j - 1
            i -= 1; j -= 1
        elif b == 2:
            i -= 1
        elif b == 3:
            j -= 1
        else:
            break
    # per item stats and boundaries
    out_items = []
    ptr = 0
    for idx, it in enumerate(items):
        ms = [match[k] for k in range(ptr, ptr + len(it["words"]))]
        ptr += len(it["words"])
        got = [m for m in ms if m is not None]
        first_t = A[got[0]]["start"] if got else None
        last_t = A[got[-1]]["end"] if got else None
        asr_words = [A[m]["w"].strip() for m in got]
        out_items.append({"key": it["key"], "kind": it["kind"], "words_n": len(it["words"]),
                          "matched": len(got), "recall": round(len(got) / max(1, len(it["words"])), 3),
                          "muqatta": it["muqatta"], "first_t": first_t, "last_t": last_t,
                          "asr_words": asr_words, "asr_text": " ".join(asr_words)})
    # boundaries: item k starts where its first matched word starts
    bounds = []
    for idx, oi in enumerate(out_items):
        if idx == 0:
            bounds.append({"key": oi["key"], "t": 0.0})
            continue
        if oi["first_t"] is None:
            bounds.append({"key": oi["key"], "t": None})
            continue
        m = [match[k] for k in range(sum(x["words_n"] for x in out_items[:idx]),
                                     sum(x["words_n"] for x in out_items[:idx + 1]))]
        m = [x for x in m if x is not None]
        k = m[0]
        dur = max(0.05, A[k]["end"] - A[k]["start"])
        ahead = min(0.30, 0.5 * dur)
        t = A[k]["start"] + 0.25 - ahead
        bounds.append({"key": oi["key"], "t": round(max(0.0, t), 3)})
    rec = {"page": n, "duration": asr["duration"], "items": out_items, "bounds": bounds,
           "asr_words": len(A),
           "asr_text": " ".join(a["w"].strip() for a in A)}
    json.dump(rec, open(out, "w"), ensure_ascii=False, indent=1)
    return rec

if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for n in range(a, b + 1):
        r = align_page(n)
        print(json.dumps({"page": n, "items": len(r["items"]),
                          "low": [x["key"] for x in r["items"] if x["recall"] < 0.65 and not x["muqatta"]],
                          "null_bounds": [x["key"] for x in r["bounds"] if x["t"] is None]}, ensure_ascii=False))
