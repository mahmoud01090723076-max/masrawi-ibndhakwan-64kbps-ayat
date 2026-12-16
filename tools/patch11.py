p = "/downloads/work/verify_coverage.py"
s = open(p).read()
s = s.replace('''    out = []
    for r in flagged:''', '''    outp = f"{W}/reports/verify_coverage_{S:03d}.json"
    out = json.load(open(outp)) if os.path.exists(outp) else []
    done = {x["key"] for x in out}
    import time
    t0 = time.time()
    for r in flagged:
        if r["key"] in done:
            continue
        if time.time() - t0 > 95:
            print("budget stop"); break''')
s = s.replace('''        out.append({"key": r["key"], "page_cov": r["cov"], "iso_cov": round(cov, 3),
                    "verdict": "ok" if cov >= OK else "defect"})''',
'''        out.append({"key": r["key"], "page_cov": r["cov"], "iso_cov": round(cov, 3),
                    "verdict": "ok" if cov >= OK else "defect"})
        json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)''')
s = s.replace('    json.dump(out, open(f"{W}/reports/verify_coverage_{S:03d}.json", "w"), ensure_ascii=False, indent=1)\n', '')
open(p, "w").write(s)
print("ok")
