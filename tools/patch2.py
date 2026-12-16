p = "/downloads/work/build_surah.py"
s = open(p).read()
# incremental report dump every 20 built files
s = s.replace('''        os.remove(src)
    return {"surah": S, "blocked": [], "files": res, "pending": pending}''',
'''        os.remove(src)
        if len(res) % 20 == 0:
            json.dump({"surah": S, "blocked": [], "files": res, "pending": ["..."]},
                      open(rep_path, "w"), ensure_ascii=False, indent=1)
    return {"surah": S, "blocked": [], "files": res, "pending": pending}''')
open(p, "w").write(s)
print("ok")
