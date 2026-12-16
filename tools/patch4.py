p = "/downloads/work/build_surah.py"
s = open(p).read()
old = '''def build(S, dry=False, budget=1e9):
    import time
    TSTART = time.time()
    items = surah_items(S)'''
new = '''def resolve_files(S):
    items = surah_items(S)
    files = []
    blocked = []
    for it in items:
        segs = []
        bad = False
        for (p, t0, t1, rec, mt, wn) in it["segs"]:
            if t0 is None or t1 is None:
                bad = True
                break
            segs.append((p, max(0.0, t0), min(t1, 1e9)))
        if bad:
            blocked.append({"key": it["key"], "reason": "BLOCKED_SKIP", "segs": it["segs"]})
            continue
        files.append({"key": it["key"], "kind": it["kind"], "muqatta": it["muqatta"], "segs": segs,
                      "recall": it["segs"][0][3], "matched": sum(x[4] for x in it["segs"]),
                      "words_n": sum(x[5] for x in it["segs"]), "asr_text": it["asr_text"]})
    for i in range(1, len(files)):
        prev = files[i - 1]
        cur = files[i]
        p_last, _, t_end = prev["segs"][-1]
        p_cur, t_start, _ = cur["segs"][0]
        if p_last == p_cur:
            files[i]["segs"][0] = (p_cur, t_end, cur["segs"][0][2])
            prev["segs"][-1] = (p_last, prev["segs"][-1][1], t_end)
    return files, blocked


def build(S, dry=False, budget=1e9):
    import time
    TSTART = time.time()
    items = surah_items(S)'''
assert old in s
s = s.replace(old, new)
# replace the in-build resolution block with a call to resolve_files
start = s.index('    items = surah_items(S)\n    rep_path')
end = s.index('    res = []\n    pending = []')
mid = '''    files, blocked = resolve_files(S)
    rep_path = f"{REP}/build_{S:03d}.json"
    done_prev = {}
    if os.path.exists(rep_path):
        try:
            old = json.load(open(rep_path))
            done_prev = {f["key"]: f for f in old.get("files", []) if f.get("size")}
        except Exception:
            done_prev = {}
    if blocked:
        return {"surah": S, "blocked": blocked, "files": [], "pending": []}
'''
s = s[:start] + mid + s[end:]
open(p, "w").write(s)
print("refactored")
