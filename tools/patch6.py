p = "/downloads/work/release.py"
s = open(p).read()
# gates(): accept sbc exclusion list
s = s.replace("def gates(S, files, counts):", "def gates(S, files, counts, sbc=None):")
s = s.replace('''    g5_defects = [f["key"] for f in files if f["recall"] < 0.65 and not f["muqatta"]]''',
'''    sbc = sbc or []
    g5_defects = [f["key"] for f in files
                  if f["recall"] < 0.65 and not f["muqatta"] and f["key"] not in sbc]''')
# load iso before gates and pass it
s = s.replace('''        g = gates(S, files, counts)''',
'''        iso_path = f"{W}/reports/verify_iso_{S:03d}.json"
        iso = json.load(open(iso_path)) if os.path.exists(iso_path) else {"results": []}
        iso_block = [x["key"] for x in iso["results"] if x["verdict"] == "block"]
        sbc = [x["key"] for x in iso["results"] if x["verdict"] == "short_but_complete"]
        if iso_block:
            print(json.dumps({"surah": S, "skip": "iso_blocked", "keys": iso_block})); continue
        g = gates(S, files, counts, sbc)
        g["surahs"][str(S)]["gate5_text"]["short_but_complete"] = sbc''')
# remove the later duplicate block
s = s.replace('''        iso_path = f"{W}/reports/verify_iso_{S:03d}.json"
        iso = json.load(open(iso_path)) if os.path.exists(iso_path) else {"results": []}
        iso_block = [x["key"] for x in iso["results"] if x["verdict"] == "block"]
        sbc = [x["key"] for x in iso["results"] if x["verdict"] == "short_but_complete"]
        if iso_block:
            print(json.dumps({"surah": S, "skip": "iso_blocked", "keys": iso_block})); continue
        ver = [{"key"''', '''        ver = [{"key"''', 1)
s = s.replace('''        json.dump(ver, open(f"{REPO}/verify-{S:03d}.json", "w"), ensure_ascii=False, indent=1)
        g["surahs"][str(S)]["gate5_text"]["short_but_complete"] = sbc''',
'''        json.dump(ver, open(f"{REPO}/verify-{S:03d}.json", "w"), ensure_ascii=False, indent=1)''')
open(p, "w").write(s)
print("ok", s.count("iso_path"), s.count("short_but_complete"))
