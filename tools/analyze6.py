import json, os, sys
from difflib import SequenceMatcher
sys.path.insert(0, "/downloads/work")
from faster_whisper import WhisperModel
from qtext_build import norm
from file_coverage_gate import expected, coverage

W = "/downloads/work"
exp = expected()
bad = ["002005", "002018", "002048", "002073", "002153", "002223"]
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1, num_workers=1)
for key in bad:
    segs, _ = m.transcribe(f"{W}/out/{key}.mp3", language="ar", beam_size=5, word_timestamps=True,
                           vad_filter=False, condition_on_previous_text=False)
    got = "".join(norm(w.word) for s in segs for w in (s.words or []) if norm(w.word))
    want = "".join(exp[key])
    sm = SequenceMatcher(None, want, got, autojunk=False)
    gaps = [(i1 - i0, i0, i1) for tag, i0, i1, j0, j1 in sm.get_opcodes() if tag in ("delete", "replace")]
    gaps.sort(reverse=True)
    longest = gaps[0] if gaps else (0, 0, 0)
    words = exp[key]
    print(json.dumps({"key": key, "cov": round(coverage(want, got), 3),
                      "longest_gap": longest[0], "at": longest[1],
                      "gap_text": want[longest[1]:longest[2]][:20],
                      "n_gaps": len(gaps), "words": len(words),
                      "asr": " ".join(s.text.strip() for s in segs)[:150]}, ensure_ascii=False))
