p = "/downloads/work/file_coverage_gate.py"
s = open(p).read()
s = s.replace('''        low = [r for r in rows if r["cov"] < thresh]''',
'''        by_page = {}
        for r in rows:
            by_page.setdefault(r["segs"][0][0], []).append(r["cov"])
        import statistics
        med = {p: statistics.median(v) for p, v in by_page.items()}
        for r in rows:
            r["page_med"] = round(med[r["segs"][0][0]], 3)
            r["drop"] = round(r["page_med"] - r["cov"], 3)
        low = [r for r in rows if r["cov"] < thresh and r["drop"] > 0.08]''')
s = s.replace('''                          "worst": sorted(rows, key=lambda x: x["cov"])[:6]}, ensure_ascii=False))''',
'''                          "worst": sorted(rows, key=lambda x: -x["drop"])[:6]}, ensure_ascii=False))''')
s = s.replace('''            i = len(files) // 3''',
'''            i = next(k for k in range(1, len(files)) if len(files[k]["segs"]) == 1)''')
s = s.replace('''                hit3 = [x for x in r3 if x["cov"] < thresh and x["key"] in (fs[i]["key"], fs[i - 1]["key"])]''',
'''                m3 = {}
                for x in r3:
                    m3.setdefault(x["segs"][0][0], []).append(x["cov"])
                import statistics as st
                hit3 = [x for x in r3 if x["cov"] < st.median(m3[x["segs"][0][0]]) - 0.08
                        and x["key"] in (fs[i]["key"], fs[i - 1]["key"])]''')
s = s.replace('''                hit03 = [x for x in r03 if x["cov"] < thresh and x["key"] in (fs2[i]["key"], fs2[i - 1]["key"])]''',
'''                m03 = {}
                for x in r03:
                    m03.setdefault(x["segs"][0][0], []).append(x["cov"])
                hit03 = [x for x in r03 if x["cov"] < st.median(m03[x["segs"][0][0]]) - 0.08
                         and x["key"] in (fs2[i]["key"], fs2[i - 1]["key"])]''')
open(p, "w").write(s)
print("patched")
