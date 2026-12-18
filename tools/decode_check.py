#!/usr/bin/env python3
"""Decode check: a master can match metadata size yet contain a broken frame, so ffprobe's
duration is right but decoding stops early. Compare ffprobe duration vs actually decoded duration.
Usage: decode_check.py <p0> <p1> [budget]
"""
import json, os, re, subprocess, sys

W = "/downloads/work"

def probe_dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())

def decoded_dur(p):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", p, "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"time=(\d+):(\d+):(\d+\.\d+)", r.stderr)
    if not m:
        return None
    h, mm, s = m[-1]
    return int(h) * 3600 + int(mm) * 60 + float(s)

def main(p0, p1, budget=100.0):
    import time
    t0 = time.time()
    out = []
    outp = f"{W}/reports/decode_check.json"
    done = json.load(open(outp)) if os.path.exists(outp) else {}
    for p in range(p0, p1 + 1):
        key = str(p)
        if key in done:
            continue
        if time.time() - t0 > budget:
            print("budget stop at", p); break
        f = f"{W}/pages/Page_{p:03d}.mp3"
        if not os.path.exists(f):
            continue
        d1 = probe_dur(f)
        d2 = decoded_dur(f)
        rec = {"probe": round(d1, 2), "decoded": None if d2 is None else round(d2, 2),
               "diff": None if d2 is None else round(d1 - d2, 2),
               "bad": d2 is None or (d1 - d2) > 1.0}
        done[key] = rec
        if rec["bad"]:
            out.append((p, rec))
    json.dump(done, open(outp, "w"), indent=1)
    print(json.dumps({"checked": len(done), "bad": out[:10], "n_bad": len([1 for v in done.values() if v['bad']])},
                     ensure_ascii=False))

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 100.0)
