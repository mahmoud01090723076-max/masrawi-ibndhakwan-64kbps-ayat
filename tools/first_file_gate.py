#!/usr/bin/env python3
"""First-file-per-page gate: transcribe the DELIVERED file itself and check its BEGINNING
matches the first words of its expected ayah.
Usage: first_file_gate.py <surah> [<surah> ...]   (or --pages 1 49)
Writes reports/first_file_NNN.json and appends to reports/first_file_all.json
"""
import json, os, sys, time
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from align import sim

W = "/downloads/work"
MODEL = "small"
NCHECK = 4

def expected_words():
    d = {}
    for f in sorted(os.listdir(f"{W}/exp")):
        if not f.startswith("page_"):
            continue
        for it in json.load(open(f"{W}/exp/{f}"))["items"]:
            d.setdefault(it["key"], []).extend([w["norm"] for w in it["words"]])
    return d

def first_files(surahs):
    out = {}
    for S in surahs:
        rp = f"{W}/reports/build_{S:03d}.json"
        if not os.path.exists(rp):
            continue
        for f in json.load(open(rp))["files"]:
            if not f.get("segs"):
                continue
            p, a, b = f["segs"][0]
            if abs(a) < 0.02:
                out[(p, f["key"])] = f
    return out

def main():
    if sys.argv[1] == "--pages":
        p0, p1 = int(sys.argv[2]), int(sys.argv[3])
        # map page -> first file via aligned items
        targets = {}
        for p in range(p0, p1 + 1):
            f = f"{W}/aligned/page_{p:03d}.json"
            if not os.path.exists(f):
                continue
            al = json.load(open(f))
            targets[(p, al["items"][0]["key"])] = {"key": al["items"][0]["key"],
                                                  "segs": [[p, 0.0, al["items"][0]["last_t"]]]}
    else:
        targets = first_files([int(a) for a in sys.argv[1:]])
    exp = expected_words()
    m = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    res = []
    t0 = time.time()
    for (p, key), f in sorted(targets.items()):
        if key == "001001":
            continue
        mp3 = f"{W}/out/{key}.mp3"
        if not os.path.exists(mp3):
            continue
        if time.time() - t0 > 95:
            print("budget stop at page", p)
            break
        segs, info = m.transcribe(mp3, language="ar", beam_size=5, word_timestamps=True,
                                  vad_filter=False, condition_on_previous_text=False)
        ws, texts = [], []
        for s in segs:
            texts.append(s.text.strip())
            ws += [w.word for w in (s.words or [])]
        from qtext_build import norm
        ws = [norm(x) for x in ws if norm(x)]
        want = exp.get(key, [])[:NCHECK]
        joined = "".join(ws[:4])

        def win_ok(w):
            if not w or not joined:
                return False
            for i in range(0, min(len(joined), len(w) + 4)):
                seg = joined[i:i + len(w) + 1]
                if sim(w, seg) >= 0.6:
                    return True
            return False
        first_ok = win_ok(want[0]) if want else False
        second_ok = win_ok(want[1]) if len(want) > 1 else True
        r = round(sim("".join(want), joined[:len("".join(want))]), 3)
        hits = sum(1 for w in want if win_ok(w))
        head = ws[:4]
        res.append({"page": p, "key": key, "want": want, "head": head,
                    "hits": hits, "first_ok": first_ok,
                    "head_sim": round(r, 3),
                    "verdict": "ok" if (first_ok and second_ok) else "defect",
                    "asr": " ".join(texts)[:120]})
    out = f"{W}/reports/first_file_{targets and min(k[0] for k in targets)}_{max(k[0] for k in targets) if targets else 0}.json"
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    bad = [r for r in res if r["verdict"] == "defect"]
    print(json.dumps({"checked": len(res), "defects": len(bad),
                      "keys": [f"{r['key']}(p{r['page']})" for r in bad]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
