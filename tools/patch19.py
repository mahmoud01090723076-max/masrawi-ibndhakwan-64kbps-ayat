p = "/downloads/work/release.py"
s = open(p).read()
old = '''        import release_gate, surah_end_gate
        se = json.load(open(f"{W}/reports/surah_end.json")) if os.path.exists(f"{W}/reports/surah_end.json") else []
        se = [x for x in se if x["surah"] == S and x["verdict"] == "defect"]
        if se:
            print(json.dumps({"surah": S, "skip": "surah_end_gate", "detail": se}, ensure_ascii=False)); continue'''
new = '''        import release_gate, surah_end_gate
        se = surah_end_gate.check(S)
        if not se.get("ok"):
            print(json.dumps({"surah": S, "skip": "surah_end_gate", "detail": se}, ensure_ascii=False)); continue'''
assert old in s, "pattern not found"
s = s.replace(old, new)
open(p, "w").write(s)
print("release.py: surah_end_gate computed on the fly")
