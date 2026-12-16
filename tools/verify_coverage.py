#!/usr/bin/env python3
"""Final verdict for coverage-flagged files: transcribe the delivered mp3 itself with `small`
and measure letter coverage against the ayah text.
Usage: verify_coverage.py <surah>
"""
import json, os, sys
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected, coverage

W = "/downloads/work"
OK = 0.85

def main(S):
    rows = [r for r in json.load(open(f"{W}/reports/file_coverage.json")) if r["surah"] == S]
    flagged = [r for r in rows if r["cov"] < 0.9 and r["drop"] > 0.08]
    exp = expected()
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    outp = f"{W}/reports/verify_coverage_{S:03d}.json"
    out = json.load(open(outp)) if os.path.exists(outp) else []
    done = {x["key"] for x in out}
    import time
    t0 = time.time()
    for r in flagged:
        if r["key"] in done:
            continue
        if time.time() - t0 > 95:
            print("budget stop"); break
        mp3 = f"{W}/out/{r['key']}.mp3"
        segs, _ = m.transcribe(mp3, language="ar", beam_size=5, word_timestamps=True,
                               vad_filter=False, condition_on_previous_text=False)
        got = "".join(norm(w.word) for s in segs for w in (s.words or []) if norm(w.word))
        want = "".join(exp.get(r["key"], []))
        cov = coverage(want, got)
        out.append({"key": r["key"], "page_cov": r["cov"], "iso_cov": round(cov, 3),
                    "verdict": "ok" if cov >= OK else "defect"})
        json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    bad = [x for x in out if x["verdict"] == "defect"]
    print(json.dumps({"surah": S, "flagged": len(flagged), "defects": len(bad),
                      "bad": [(x["key"], x["page_cov"], x["iso_cov"]) for x in bad],
                      "ok_sample": [(x["key"], x["page_cov"], x["iso_cov"]) for x in out
                                    if x["verdict"] == "ok"][:8]}, ensure_ascii=False))

if __name__ == "__main__":
    main(int(sys.argv[1]))
