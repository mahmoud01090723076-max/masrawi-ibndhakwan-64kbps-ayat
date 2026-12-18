p = "/downloads/work/release_gate.py"
s = open(p).read()
s = s.replace('''        if cov >= ISO_OK:
            continue''',
'''        if cov >= ISO_OK:
            cache[key] = {"key": key, "iso_cov": round(cov, 3), "swallowed": False, "sig": sig}
            json.dump(cache, open(cachep, "w"), ensure_ascii=False)
            continue''')
open(p, "w").write(s)

p = "/downloads/work/release.py"
s = open(p).read()
s = s.replace('''        import release_gate
        rg = release_gate.check(S)''',
'''        import release_gate, surah_end_gate
        se = json.load(open(f"{W}/reports/surah_end.json")) if os.path.exists(f"{W}/reports/surah_end.json") else []
        se = [x for x in se if x["surah"] == S and x["verdict"] == "defect"]
        if se:
            print(json.dumps({"surah": S, "skip": "surah_end_gate", "detail": se}, ensure_ascii=False)); continue
        rg = release_gate.check(S)''')
open(p, "w").write(s)
print("ok")
