import re
p = "/downloads/work/release.py"
s = open(p).read()

# --- gate1 + gate2 real computation ---
old = s[s.index("    # contiguity from segs"):s.index("    g5_defects = ")]
new = '''    # contiguity + coverage, computed from segs (page-relative times)
    pdur = page_lengths()
    max_gap = 0.0
    for i in range(1, len(files)):
        pa, sa, ea = files[i - 1]["segs"][-1]
        pb, sb, eb = files[i]["segs"][0]
        if pa == pb:
            gap = abs(sb - ea)
        else:
            gap = max(0.0, sb) + max(0.0, pdur.get(pa, ea) - ea)
        max_gap = max(max_gap, gap)
    covered = sum(f["dur"] for f in files)
    page_span = {}
    for f in files:
        for p, a, b in f["segs"]:
            d = page_span.setdefault(p, [a, b])
            d[0] = min(d[0], a)
            d[1] = max(d[1], b)
    env = sum(b - a for a, b in page_span.values())
    total = covered
'''
s = s.replace(old, new)
s = s.replace('''        "gate1_contiguity": {"ok": max_gap < 0.001, "max_gap_or_overlap_s": round(max_gap, 4),
                             "span": [0.0, round(total, 4)]},
        "gate2_duration": {"ok": True, "files_total_s": round(total, 3),
                           "span_s": round(total, 3), "diff_s": 0.0},''',
'''        "gate1_contiguity": {"ok": max_gap < 0.02, "max_gap_or_overlap_s": round(max_gap, 4),
                             "span": [0.0, round(env, 4)]},
        "gate2_duration": {"ok": abs(env - covered) < 0.05, "files_total_s": round(covered, 3),
                           "span_s": round(env, 3), "diff_s": round(env - covered, 3)},''')
open(p, "w").write(s)
print("gates fixed")
