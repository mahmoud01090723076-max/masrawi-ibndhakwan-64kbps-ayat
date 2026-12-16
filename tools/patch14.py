p = "/downloads/work/release_gate.py"
s = open(p).read()
s = s.replace('''    out = {"surah": S, "coverage_gate": "trusted", "flagged": len(flagged), "defects": [],
           "checked": 0}''',
'''    cachep = f"{W}/reports/release_gate_cache_{S:03d}.json"
    cache = json.load(open(cachep)) if os.path.exists(cachep) else {}
    out = {"surah": S, "coverage_gate": "trusted", "flagged": len(flagged), "defects": [],
           "checked": 0, "cached": 0}''')
s = s.replace('''        out["checked"] += 1''',
'''        sig = json.dumps(r["segs"])
        if cache.get(key, {}).get("sig") == sig:
            out["cached"] += 1
            if cache[key]["swallowed"]:
                out["defects"].append(cache[key])
            continue
        out["checked"] += 1''')
s = s.replace('''        out["defects"].append({"key": key, "page_cov": r["cov"], "iso_cov": round(cov, 3),
                               "presence": hits, "swallowed": bool(hits)})''',
'''        rec = {"key": key, "page_cov": r["cov"], "iso_cov": round(cov, 3),
               "presence": hits, "swallowed": bool(hits)}
        cache[key] = dict(rec, sig=sig)
        json.dump(cache, open(cachep, "w"), ensure_ascii=False)
        out["defects"].append(rec)''')
open(p, "w").write(s)
print("cached")
