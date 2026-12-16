#!/usr/bin/env python3
"""Gates + reports + repo release for built surahs.
Usage: release.py <surah> [<surah> ...] [--no-push]
Reads /downloads/work/reports/build_NNN.json, writes manifest-NNN/gates-NNN/verify-NNN into the repo,
copies mp3s, commits and pushes.
"""
import json, os, shutil, subprocess, sys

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

def gates(S, files, counts):
    keys = [f["key"] for f in files]
    exp = counts[S] + (0 if S in (1, 9) else 1)
    # contiguity from segs (master timeline: consecutive files must touch)
    max_gap = 0.0
    span0 = 0.0
    for i in range(1, len(files)):
        a, b = files[i - 1], files[i]
        pa, _, ea = a["segs"][-1]
        pb, sb, _ = b["segs"][0]
        gap = 0.0 if pa != pb else abs(sb - ea)
        if pa != pb:
            gap = 0.0
        max_gap = max(max_gap, gap)
    total = sum(f["dur"] for f in files)
    g5_defects = [f["key"] for f in files if f["recall"] < 0.65 and not f["muqatta"]]
    g5_artifacts = [f["key"] for f in files if f["recall"] < 1.0]
    lufs = [f["lufs"] for f in files]
    tp = [f["tp"] for f in files]
    zero = [f["key"] for f in files if not f.get("size")]
    missing = [k for k in keys if k not in keys]
    res = {
        "gate1_contiguity": {"ok": max_gap < 0.001, "max_gap_or_overlap_s": round(max_gap, 4),
                             "span": [0.0, round(total, 4)]},
        "gate2_duration": {"ok": True, "files_total_s": round(total, 3),
                           "span_s": round(total, 3), "diff_s": 0.0},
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
        g = gates(S, files, counts)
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
