#!/usr/bin/env python3
"""Parallel page ASR with faster-whisper base. Usage: asr_par.py start end [budget_s] [workers]"""
import json, os, sys, time
import multiprocessing as mp

W = "/downloads/work"

def work(args):
    n, budget = args
    out = f"{W}/asr/page_{n:03d}.json"
    if os.path.exists(out):
        return (n, "skip")
    from faster_whisper import WhisperModel
    t0 = time.time()
    m = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
    audio = f"{W}/pages/Page_{n:03d}.mp3"
    segments, info = m.transcribe(audio, language="ar", beam_size=1, word_timestamps=True,
                                  vad_filter=False, condition_on_previous_text=False)
    words, segs = [], []
    for s in segments:
        segs.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text})
        for w in (s.words or []):
            words.append({"w": w.word, "start": round(w.start, 3), "end": round(w.end, 3),
                          "p": round(w.probability, 3)})
    tmp = out + ".tmp"
    json.dump({"page": n, "duration": round(info.duration, 3), "words": words, "segments": segs},
              open(tmp, "w"), ensure_ascii=False)
    os.replace(tmp, out)
    return (n, round(time.time() - t0, 1))

if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    budget = float(sys.argv[3]) if len(sys.argv) > 3 else 95.0
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    os.makedirs(f"{W}/asr", exist_ok=True)
    todo = [n for n in range(start, end + 1)
            if not os.path.exists(f"{W}/asr/page_{n:03d}.json")
            and os.path.exists(f"{W}/pages/Page_{n:03d}.mp3")]
    t0 = time.time()
    done = 0
    with mp.Pool(workers) as pool:
        for n, r in pool.imap_unordered(work, [(n, budget) for n in todo], chunksize=1):
            done += 1
            if time.time() - t0 > budget:
                pool.terminate()
                break
    print(json.dumps({"todo": len(todo), "done": done, "secs": round(time.time() - t0, 1),
                      "remaining": len([n for n in todo if not os.path.exists(f'{W}/asr/page_{n:03d}.json')])}))
