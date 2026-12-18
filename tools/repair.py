#!/usr/bin/env python3
"""Gap repair: find ASR gaps > 2.5s, check window energy, transcribe the window alone,
merge recovered words into the page word list.
Usage: repair.py <start> <end> [--force]
Writes asr/page_NNN.json (in place, backup .orig once) and reports/gaps_NNN.json
"""
import json, os, re, subprocess, sys, time

W = "/downloads/work"
MODEL = os.environ.get("REPAIR_MODEL", "base")
GAP_MIN = 2.5
ENERGY_DB = -42.0

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(" ".join(cmd) + "\n" + p.stderr[-800:])
    return p

def mean_volume(path, t0, t1):
    p = run(["ffmpeg", "-v", "info", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", path,
             "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr)
    return float(m.group(1)) if m else None

_model = None
def model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    return _model

def transcribe_window(path, t0, t1):
    wav = f"{W}/tmp/win_{os.getpid()}.wav"
    os.makedirs(f"{W}/tmp", exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", path,
         "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav])
    segs, info = model().transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                                    vad_filter=False, condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in (s.words or []):
            out.append({"w": w.word, "start": round(w.start + t0, 3), "end": round(w.end + t0, 3),
                        "p": round(w.probability, 3), "win": True})
    os.remove(wav)
    return out

def repair(n, force=False):
    f = f"{W}/asr/page_{n:03d}.json"
    d = json.load(open(f))
    if d.get("repaired") and not force:
        return None
    if not os.path.exists(f + ".orig"):
        json.dump(d, open(f + ".orig", "w"), ensure_ascii=False)
    audio = f"{W}/pages/Page_{n:03d}.mp3"
    words = sorted(d["words"], key=lambda w: w["start"])
    gaps = []
    prev_end = 0.0
    for w in words:
        if w["start"] - prev_end > GAP_MIN:
            gaps.append((prev_end, w["start"]))
        prev_end = max(prev_end, w["end"])
    if d["duration"] - prev_end > GAP_MIN:
        gaps.append((prev_end, d["duration"]))
    rec = []
    added = 0
    for (g0, g1) in gaps:
        mv = mean_volume(audio, g0, g1)
        r = {"gap": [round(g0, 2), round(g1, 2)], "mean_db": mv, "action": "silence"}
        if mv is not None and mv > ENERGY_DB:
            pad0 = max(0.0, g0 - 0.4)
            pad1 = min(d["duration"], g1 + 0.4)
            ws = transcribe_window(audio, pad0, pad1)
            keep = [w for w in ws if not any(abs(w["start"] - x["start"]) < 0.25 and
                                              abs(w["end"] - x["end"]) < 0.25 for x in words)]
            r.update({"action": "transcribed", "words": len(keep),
                      "text": " ".join(w["w"].strip() for w in keep)})
            words.extend(keep)
            added += len(keep)
        rec.append(r)
    words.sort(key=lambda w: w["start"])
    d["words"] = words
    d["repaired"] = True
    d["gap_report"] = rec
    json.dump(d, open(f, "w"), ensure_ascii=False)
    return {"page": n, "gaps": len(gaps), "added_words": added,
            "energetic_gaps": sum(1 for r in rec if r["action"] == "transcribed")}

if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    force = "--force" in sys.argv
    t0 = time.time()
    out = []
    for n in range(a, b + 1):
        f = f"{W}/asr/page_{n:03d}.json"
        if not os.path.exists(f):
            continue
        if time.time() - t0 > 100:
            print("budget stop at", n); break
        r = repair(n, force)
        if r and (r["gaps"] or r["added_words"]):
            out.append(r)
    print(json.dumps({"repaired": out}, ensure_ascii=False))
