p = "/downloads/work/release.py"
s = open(p).read()
s = s.replace('''        bas = [f for f in files if f["key"].endswith("000") and f.get("dur", 99) < 4.6]''',
'''        basmed = basmala_median(S)
        bas = [f for f in files if f["key"].endswith("000") and f.get("dur", 99) < basmed - 0.8]''')
s = s.replace('''def blocked_sum(S, files, meta):''',
'''def basmala_median(S):
    """Median duration of this riwaya's basmala files (built so far); relative threshold = median - 0.8."""
    durs = []
    for f in os.listdir(f"{W}/reports"):
        if not f.startswith("build_"):
            continue
        try:
            r = json.load(open(f"{W}/reports/{f}"))
        except Exception:
            continue
        for x in r.get("files", []):
            if x.get("key", "").endswith("000") and x.get("dur"):
                durs.append(x["dur"])
    if len(durs) < 5:
        return 5.2
    durs.sort()
    return durs[len(durs) // 2]


def blocked_sum(S, files, meta):''')
open(p, "w").write(s)
print("basmala relative threshold wired")
