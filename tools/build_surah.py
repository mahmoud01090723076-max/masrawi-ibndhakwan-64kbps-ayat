#!/usr/bin/env python3
"""Build per-ayah mp3 files for one surah from page alignments.
Usage: build_surah.py <surah> [--dry]
Writes files into /downloads/work/out/<SSSAAA>.mp3 and reports into /downloads/work/reports/
"""
import json, os, subprocess, sys, shutil, re

W = "/downloads/work"
OUT = f"{W}/out"
TMP = f"{W}/tmp"
WAV = f"{W}/wav"
REP = f"{W}/reports"
for d in (OUT, TMP, WAV, REP):
    os.makedirs(d, exist_ok=True)

LUFS_I, LUFS_TP, LUFS_LRA = -19, -1.5, 11

def run(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode != 0:
        raise RuntimeError(f"cmd failed: {' '.join(cmd)}\n{p.stderr[-1500:]}")
    return p

def page_wav(n):
    f = f"{WAV}/page_{n:03d}.wav"
    if not os.path.exists(f):
        tmp = f + ".tmp.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", f"{W}/pages/Page_{n:03d}.mp3",
             "-ac", "2", "-ar", "22050", "-c:a", "pcm_s16le", tmp])
        os.replace(tmp, f)
    return f

def dur_of(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(p.stdout.strip())

def cut_wav(page, t0, t1, dst):
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.4f}", "-to", f"{t1:.4f}",
         "-i", page_wav(page), "-c:a", "pcm_s16le", "-ac", "2", "-ar", "22050", dst])

def concat_wavs(paths, dst):
    lst = dst + ".txt"
    with open(lst, "w") as fh:
        for p in paths:
            fh.write("file '%s'\n" % p)
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-c:a", "pcm_s16le", "-ac", "2", "-ar", "22050", dst])
    os.remove(lst)

def measure(path):
    """Integrated loudness + true peak of an mp3, via loudnorm pass1 (robust)."""
    p = run(["ffmpeg", "-y", "-v", "info", "-i", path,
             "-af", "loudnorm=I=-19:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if m:
        try:
            d = json.loads(m.group(0))
            i = float(d["input_i"]); tp = float(d["input_tp"])
            if i > -70:
                return i, tp
        except Exception:
            pass
    p = run(["ffmpeg", "-y", "-v", "info", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = p.stderr[p.stderr.rfind("Summary"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    return (float(i.group(1)) if i else None), (float(tp.group(1)) if tp else None)

def loudnorm_encode(src_wav, dst_mp3):
    p1 = run(["ffmpeg", "-y", "-v", "info", "-i", src_wav,
              "-af", f"loudnorm=I={LUFS_I}:TP={LUFS_TP}:LRA={LUFS_LRA}:print_format=json",
              "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    if not m:
        raise RuntimeError("loudnorm pass1 parse failed: " + p1.stderr[-800:])
    d = json.loads(m.group(0))
    af = (f"loudnorm=I={LUFS_I}:TP={LUFS_TP}:LRA={LUFS_LRA}"
          f":measured_I={d['input_i']}:measured_TP={d['input_tp']}"
          f":measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}"
          f":offset={d['target_offset']}:linear=true")
    def enc(extra):
        run(["ffmpeg", "-y", "-v", "error", "-i", src_wav, "-af", af + extra,
             "-c:a", "libmp3lame", "-b:a", "64k", "-ar", "22050", "-ac", "2",
             "-write_xing", "1", "-id3v2_version", "0", dst_mp3])
    enc("")
    lufs, tp = measure(dst_mp3)
    for _ in range(3):
        if lufs is None or abs(lufs - LUFS_I) <= 0.05:
            break
        delta = LUFS_I - lufs
        enc(f",volume={delta:.2f}dB")
        lufs, tp = measure(dst_mp3)
    return {"lufs": lufs, "tp": tp, "lra": 0.0}

def surah_items(S):
    sp = json.load(open(f"{W}/exp/_surah_pages.json"))
    pages = sp[str(S)]
    seq = []   # (page, key, kind, t_start, t_end, recall, words_n, matched)
    for p in pages:
        al = json.load(open(f"{W}/aligned/page_{p:03d}.json"))
        bounds = {b["key"]: b["t"] for b in al["bounds"]}
        items = al["items"]
        for i, it in enumerate(items):
            t0 = bounds.get(it["key"])
            t1 = bounds.get(items[i + 1]["key"]) if i + 1 < len(items) else al["duration"]
            if t0 is None:
                t1 = None
            seq.append({"page": p, "key": it["key"], "kind": it["kind"], "t0": t0, "t1": t1,
                        "recall": it["recall"], "words_n": it["words_n"],
                        "matched": it["matched"], "muqatta": it["muqatta"],
                        "asr_text": it["asr_text"], "pdur": al["duration"]})
    # keep only items of this surah
    pre = f"{S:03d}"
    seq = [x for x in seq if x["key"].startswith(pre)]
    # merge consecutive same-key (ayah spanning pages)
    merged = []
    for x in seq:
        if merged and merged[-1]["key"] == x["key"]:
            merged[-1]["segs"].append((x["page"], x["t0"], x["t1"], x["recall"], x["matched"], x["words_n"]))
        else:
            merged.append({"key": x["key"], "kind": x["kind"], "muqatta": x["muqatta"],
                           "segs": [(x["page"], x["t0"], x["t1"], x["recall"], x["matched"], x["words_n"])],
                           "asr_text": x["asr_text"]})
    return merged

def build(S, dry=False, budget=1e9):
    import time
    TSTART = time.time()
    items = surah_items(S)
    rep_path = f"{REP}/build_{S:03d}.json"
    done_prev = {}
    if os.path.exists(rep_path):
        try:
            old = json.load(open(rep_path))
            done_prev = {f["key"]: f for f in old.get("files", []) if f.get("size")}
        except Exception:
            done_prev = {}
    files = []
    blocked = []
    for it in items:
        # resolve segment times; missing bound => BLOCKED_SKIP
        segs = []
        bad = False
        for (p, t0, t1, rec, mt, wn) in it["segs"]:
            if t0 is None or t1 is None:
                bad = True
                break
            segs.append((p, max(0.0, t0), min(t1, 1e9)))
        if bad:
            blocked.append({"key": it["key"], "reason": "BLOCKED_SKIP", "segs": it["segs"]})
            continue
        # normalise: consecutive page segments
        for i in range(len(segs) - 1):
            if segs[i][0] + 1 == segs[i + 1][0] and abs(segs[i][2] - segs[i + 1][1]) < 0.05:
                segs[i + 1] = (segs[i + 1][0], segs[i][1] if False else segs[i + 1][1], segs[i + 1][2])
        files.append({"key": it["key"], "kind": it["kind"], "muqatta": it["muqatta"], "segs": segs,
                      "recall": it["segs"][0][3], "matched": sum(x[4] for x in it["segs"]),
                      "words_n": sum(x[5] for x in it["segs"]), "asr_text": it["asr_text"]})
    if blocked:
        return {"surah": S, "blocked": blocked, "files": []}
    # make contiguous: each file starts where the previous ended
    for i in range(1, len(files)):
        prev = files[i - 1]
        cur = files[i]
        p_last, _, t_end = prev["segs"][-1]
        p_cur, t_start, _ = cur["segs"][0]
        if p_last == p_cur:
            files[i]["segs"][0] = (p_cur, t_end, cur["segs"][0][2])
            prev["segs"][-1] = (p_last, prev["segs"][-1][1], t_end)
    res = []
    pending = []
    for f in files:
        dst = f"{OUT}/{f['key']}.mp3"
        if f["key"] in done_prev and os.path.exists(dst):
            res.append(done_prev[f["key"]])
            continue
        if time.time() - TSTART > budget:
            pending.append(f["key"])
            continue
        seg_paths = []
        for j, (p, t0, t1) in enumerate(f["segs"]):
            if t1 - t0 < 0.03:
                continue
            sp = f"{TMP}/{S:03d}_{f['key']}_{j}.wav"
            cut_wav(p, t0, t1, sp)
            seg_paths.append(sp)
        if not seg_paths:
            res.append({"key": f["key"], "error": "empty"})
            continue
        src = f"{TMP}/{S:03d}_{f['key']}.wav"
        if len(seg_paths) == 1:
            shutil.move(seg_paths[0], src)
        else:
            concat_wavs(seg_paths, src)
            for sp in seg_paths:
                os.remove(sp)
        if not dry:
            m = loudnorm_encode(src, dst)
        else:
            m = {"lufs": 0, "tp": 0, "lra": 0}
        dur = dur_of(src)
        if not dry:
            mp3dur = dur_of(dst)
        else:
            mp3dur = 0.0
        res.append({"key": f["key"], "kind": f["kind"], "dur": round(dur, 4), "mp3_dur": round(mp3dur, 4),
                    "size": os.path.getsize(dst) if not dry else 0, "recall": f["recall"],
                    "matched": f["matched"], "words_n": f["words_n"], "muqatta": f["muqatta"],
                    "lufs": m["lufs"], "tp": m["tp"], "lra": m["lra"],
                    "segs": [[p, round(a, 3), round(b, 3)] for p, a, b in f["segs"]],
                    "asr_text": f["asr_text"]})
        os.remove(src)
        if len(res) % 20 == 0:
            json.dump({"surah": S, "blocked": [], "files": res, "pending": ["..."]},
                      open(rep_path, "w"), ensure_ascii=False, indent=1)
    return {"surah": S, "blocked": [], "files": res, "pending": pending}

if __name__ == "__main__":
    S = int(sys.argv[1])
    dry = "--dry" in sys.argv
    budget = 1e9
    for a in sys.argv[1:]:
        if a.startswith("--budget="):
            budget = float(a.split("=", 1)[1])
    r = build(S, dry, budget)
    json.dump(r, open(f"{REP}/build_{S:03d}.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"surah": S, "blocked": len(r["blocked"]), "files": len(r["files"]),
                      "pending": len(r.get("pending", [])),
                      "keys": [f["key"] for f in r["files"]][:5],
                      "durs": [f.get("dur") for f in r["files"]][:5]}, ensure_ascii=False))
