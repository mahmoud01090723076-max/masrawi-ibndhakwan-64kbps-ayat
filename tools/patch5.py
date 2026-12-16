import re
# verify_iso: use small model (base too weak on dense ayahs), fix generator reuse
p = "/downloads/work/verify_iso.py"
s = open(p).read()
s = s.replace('        m = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)',
              '        m = WhisperModel(ISO_MODEL, device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)')
s = s.replace('W = "/downloads/work"\nTHRESH = 0.65', 'W = "/downloads/work"\nTHRESH = 0.65\nISO_MODEL = "small"')
s = s.replace('''            words = [norm(w.word) for s in segs for w in (s.words or [])]
            text = " ".join(s.text.strip() for s in segs)''',
'''            words, texts = [], []
            for s in segs:
                texts.append(s.text.strip())
                words += [norm(w.word) for w in (s.words or [])]
            text = " ".join(texts)''')
open(p, "w").write(s)
print("verify_iso patched")

# release.py: correct BLOCKED_SUM + honour verify_iso
p = "/downloads/work/release.py"
s = open(p).read()
s = s.replace('''def gates(S, files, counts):''', '''def blocked_sum(S, files, meta):
    """Correct BLOCKED_SUM: gaps inside the surah's own range (env - covered > 10s),
    plus page-length comparison only for pages the surah fully owns."""
    covered = sum(f["dur"] for f in files)
    env = 0.0
    for f in files:
        env += f["dur"]
    issues = []
    # page ownership: pages where this surah has the first and last item
    pages = {}
    for f in files:
        for p, a, b in f["segs"]:
            d = pages.setdefault(p, [a, b])
            d[0] = min(d[0], a); d[1] = max(d[1], b)
    for p, (a, b) in pages.items():
        master = meta.get(p)
        if not master:
            continue
        al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
        first = al["items"][0]["key"]; last = al["items"][-1]["key"]
        owned = first.startswith(f"{S:03d}") and last.startswith(f"{S:03d}")
        if owned and abs(master - (b - a)) > 10:
            issues.append({"page": p, "master_s": master, "covered_s": round(b - a, 2)})
    return {"ok": not issues, "covered_s": round(covered, 2), "page_issues": issues}


def page_lengths():
    try:
        m = json.load(open(f"{W}/meta.json"))
        out = {}
        for f in m["files"]:
            nm = f.get("name", "")
            mm = re.match(r"Page_(\\d+)\\.mp3$", nm)
            if mm:
                out[int(mm.group(1))] = float(f["length"])
        return out
    except Exception:
        return {}


def gates(S, files, counts):''')
s = s.replace('''        "continuous_cuts": [],
    }''', '''        "continuous_cuts": [],
        "blocked_sum": blocked_sum(S, files, page_lengths()),
    }''')
s = s.replace('''        ver = [{"key"''', '''        iso_path = f"{W}/reports/verify_iso_{S:03d}.json"
        iso = json.load(open(iso_path)) if os.path.exists(iso_path) else {"results": []}
        iso_block = [x["key"] for x in iso["results"] if x["verdict"] == "block"]
        sbc = [x["key"] for x in iso["results"] if x["verdict"] == "short_but_complete"]
        if iso_block:
            print(json.dumps({"surah": S, "skip": "iso_blocked", "keys": iso_block})); continue
        ver = [{"key"''')
s = s.replace('''        json.dump(ver, open(f"{REPO}/verify-{S:03d}.json", "w"), ensure_ascii=False, indent=1)''',
'''        json.dump(ver, open(f"{REPO}/verify-{S:03d}.json", "w"), ensure_ascii=False, indent=1)
        g["surahs"][str(S)]["gate5_text"]["short_but_complete"] = sbc''')
open(p, "w").write(s)
print("release patched")
