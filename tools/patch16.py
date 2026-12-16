p = "/downloads/work/file_coverage_gate.py"
s = open(p).read()
s = s.replace('''        low = [r for r in rows if r["cov"] < thresh and r["drop"] > 0.08]''',
'''        medc = {}
        for r in rows:
            medc.setdefault(r["segs"][0][0], []).append(r["min_chunk"])
        medc = {p: statistics.median(v) for p, v in medc.items()}
        for r in rows:
            r["chunk_drop"] = round(medc[r["segs"][0][0]] - r["min_chunk"], 3)
        low = [r for r in rows if (r["cov"] < thresh and r["drop"] > 0.08)
               or r["chunk_drop"] > 0.08]''')
s = s.replace('''                          "worst": sorted(rows, key=lambda x: -x["drop"])[:6]}, ensure_ascii=False))''',
'''                          "worst": sorted(rows, key=lambda x: -x["chunk_drop"])[:4]}, ensure_ascii=False))''')
open(p, "w").write(s)

p = "/downloads/work/release_gate.py"
s = open(p).read()
s = s.replace('''    flagged = [r for r in rows if r["cov"] < COV_MIN and med[r["segs"][0][0]] - r["cov"] > DROP]''',
'''    medc = {}
    for r in rows:
        medc.setdefault(r["segs"][0][0], []).append(r["min_chunk"])
    medc = {k: statistics.median(v) for k, v in medc.items()}
    flagged = [r for r in rows
               if (r["cov"] < COV_MIN and med[r["segs"][0][0]] - r["cov"] > DROP)
               or medc[r["segs"][0][0]] - r["min_chunk"] > DROP]''')
open(p, "w").write(s)
print("wired chunked")
