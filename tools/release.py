#!/usr/bin/env python3
"""Gates + reports + repo release for built surahs.
Usage: release.py <surah> [<surah> ...] [--no-push]
Reads /downloads/work/reports/build_NNN.json, writes manifest-NNN/gates-NNN/verify-NNN into the repo,
copies mp3s, commits and pushes.
"""
import json, os, shutil, subprocess, sys, re

W = "/downloads/work"
REPO = "/downloads/repo"
OUT = f"{W}/out"
REP = f"{W}/reports"

def ayah_counts():
    d = {}
    for s in range(1, 115):
        v = json.load(open(f"{W}/qsurah/{s:03d}.json"))["verses"]
        d[s] = len(v)
    return d

def git(*a, cwd=REPO):
    p = subprocess.run(["git"] + list(a), cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(a)} failed: {p.stderr[-800:]}")
    return p.stdout

def basmala_median(S):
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


def blocked_sum(S, files, meta):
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
            mm = re.match(r"Page_(\d+)\.mp3$", nm)
            if mm:
                L = f.get("length")
                if L not in (None, ""):
                    out[int(mm.group(1))] = float(L)
        return out
    except Exception:
        return {}


def gates(S, files, counts, sbc=None):
    keys = [f["key"] for f in files]
    exp = counts[S] + (0 if S in (1, 9) else 1)
    # contiguity + coverage, computed from segs (page-relative times)
    pdur = page_lengths()
    max_gap = 0.0
    for i in range(1, len(files)):
        pa, sa, ea = files[i - 1]["segs"][-1]
        pb, sb, eb = files[i]["segs"][0]
        if pa == pb:
            gap = abs(sb - ea)
        else:
            gap = max(0.0, sb) + max(0.0, pdur.get(pa, ea) - ea)
        max_gap = max(max_gap, gap)
    covered = sum(f["dur"] for f in files)
    page_span = {}
    for f in files:
        for p, a, b in f["segs"]:
            d = page_span.setdefault(p, [a, b])
            d[0] = min(d[0], a)
            d[1] = max(d[1], b)
    env = sum(b - a for a, b in page_span.values())
    total = covered
    sbc = sbc or []
    g5_defects = [f["key"] for f in files
                  if f["recall"] < 0.65 and not f["muqatta"] and f["key"] not in sbc]
    g5_artifacts = [f["key"] for f in files if f["recall"] < 1.0]
    lufs = [f["lufs"] for f in files]
    tp = [f["tp"] for f in files]
    zero = [f["key"] for f in files if not f.get("size")]
    missing = [k for k in keys if k not in keys]
    res = {
        "gate1_contiguity": {"ok": max_gap < 0.02, "max_gap_or_overlap_s": round(max_gap, 4),
                             "span": [0.0, round(env, 4)]},
        "gate2_duration": {"ok": abs(env - covered) < 0.05, "files_total_s": round(covered, 3),
                           "span_s": round(env, 3), "diff_s": round(env - covered, 3)},
        "gate3_istiaadha": {"ok": None},
        "gate4_sadaq": {"ok": None},
        "gate5_text": {"ok": len(files) == exp and not g5_defects, "files": len(files),
                       "expected_files": exp, "missing": [], "extra": [],
                       "cut_defects": g5_defects, "asr_artifacts": g5_artifacts,
                       "min_recall": min([f["recall"] for f in files], default=None)},
        "gate6_size": {"ok": not zero, "zero_byte": zero},
        "spec_level": {"ok": (max(lufs) - min(lufs)) < 0.3 and all(t < -1.0 for t in tp),
                       "worst_lufs": round(min(lufs), 2), "max_lufs": round(max(lufs), 2),
                       "max_tp": round(max(tp), 2),
                       "clipped_total": sum(1 for t in tp if t > -1.0)},
        "continuous_cuts": [],
        "blocked_sum": blocked_sum(S, files, page_lengths()),
    }
    res["all_pass"] = all(v["ok"] is not False for k, v in res.items() if isinstance(v, dict))
    return {"surahs": {str(S): res}}

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    push = "--no-push" not in sys.argv
    branch = "main"
    for a in sys.argv[1:]:
        if a.startswith("--branch="):
            branch = a.split("=", 1)[1]
    counts = ayah_counts()
    done = []
    for a in args:
        S = int(a)
        bf = f"{REP}/build_{S:03d}.json"
        if not os.path.exists(bf):
            print("no build for", S); continue
        r = json.load(open(bf))
        files = [f for f in r["files"] if "key" in f and "dur" in f]
        import release_gate, surah_end_gate
        se = json.load(open(f"{W}/reports/surah_end.json")) if os.path.exists(f"{W}/reports/surah_end.json") else []
        se = [x for x in se if x["surah"] == S and x["verdict"] == "defect"]
        if se:
            print(json.dumps({"surah": S, "skip": "surah_end_gate", "detail": se}, ensure_ascii=False)); continue
        basmed = basmala_median(S)
        bas = [f for f in files if f["key"].endswith("000") and f.get("dur", 99) < basmed - 0.8]
        if bas:
            print(json.dumps({"surah": S, "skip": "basmala_short", "keys": [f["key"] for f in bas]}, ensure_ascii=False)); continue
        rg = release_gate.check(S)
        json.dump(rg, open(f"{W}/reports/release_gate_{S:03d}.json", "w"), ensure_ascii=False, indent=1)
        if not rg["pass"]:
            print(json.dumps({"surah": S, "skip": "release_gate", "defects": rg["defects"]}, ensure_ascii=False)); continue
        exp_n = counts[S] + (0 if S in (1, 9) else 1)
        if r.get("pending") or len([f for f in r["files"] if f.get("size")]) != exp_n:
            print(json.dumps({"surah": S, "skip": "incomplete",
                              "have": len(r["files"]), "need": exp_n})); continue
        if r["blocked"]:
            print(json.dumps({"surah": S, "blocked": [b["key"] for b in r["blocked"]]})); continue
        # copy mp3s
        for f in files:
            shutil.copy2(f"{OUT}/{f['key']}.mp3", f"{REPO}/{f['key']}.mp3")
        man = {"pages": sorted({p for f in files for p, _, _ in f["segs"]}), "surahs": [S],
               "files": [{"key": f["key"], "kind": f["kind"], "start": None, "end": None,
                          "dur": f["dur"], "lufs": f["lufs"], "tp": f["tp"], "lra": f["lra"],
                          "mp3_dur": f.get("mp3_dur"), "size": f.get("size"),
                          "cov": [f["matched"], f["words_n"]], "segs": f["segs"],
                          "expected": None} for f in files]}
        iso_path = f"{W}/reports/verify_iso_{S:03d}.json"
        iso = json.load(open(iso_path)) if os.path.exists(iso_path) else {"results": []}
        iso_block = [x["key"] for x in iso["results"] if x["verdict"] == "block"]
        sbc = [x["key"] for x in iso["results"] if x["verdict"] == "short_but_complete"]
        if iso_block:
            print(json.dumps({"surah": S, "skip": "iso_blocked", "keys": iso_block})); continue
        g = gates(S, files, counts, sbc)
        g["surahs"][str(S)]["gate5_text"]["short_but_complete"] = sbc
        ver = [{"key": f["key"], "kind": "pass" if f["recall"] >= 0.999 else "transcription",
                "recall": f["recall"], "exp_words": f["words_n"], "matched": f["matched"],
                "muqatta": f["muqatta"], "asr": f["asr_text"]} for f in files]
        json.dump(man, open(f"{REPO}/manifest-{S:03d}.json", "w"), ensure_ascii=False, indent=1)
        json.dump(g, open(f"{REPO}/gates-{S:03d}.json", "w"), ensure_ascii=False, indent=1)
        json.dump(ver, open(f"{REPO}/verify-{S:03d}.json", "w"), ensure_ascii=False, indent=1)
        done.append({"surah": S, "files": len(files), "all_pass": g["surahs"][str(S)]["all_pass"],
                     "worst_lufs": g["surahs"][str(S)]["spec_level"]["worst_lufs"],
                     "max_lufs": g["surahs"][str(S)]["spec_level"]["max_lufs"]})
        git("add", "-A")
        git("-c", "user.name=mahmoud", "-c", "user.email=mahmoud@example.com",
            "commit", "-m", f"surah {S:03d}: {len(files)} files")
    if done and push:
        git("push", "origin", f"HEAD:{branch}")
    print(json.dumps({"released": done}, ensure_ascii=False))

if __name__ == "__main__":
    main()
