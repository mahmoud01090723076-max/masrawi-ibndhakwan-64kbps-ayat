p = "/downloads/work/release_gate.py"
s = open(p).read()
old_start = s.index("def presence(")
old_end = s.index("_m = None")
new = '''def presence(page, cut, first_words, dur):
    """Main's recipe: window [cut-4.5, cut+2.5]; glue the first TWO expected words; look for that
    string inside the glued transcript of words that FINISHED at least 0.35s before the cut."""
    lo, hi = max(0.0, cut - 4.5), min(dur, cut + 2.5)
    wav = f"{W}/tmp/rg_{os.getpid()}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo:.3f}", "-to", f"{hi:.3f}",
                    "-i", f"{W}/pages/Page_{page:03d}.mp3", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", wav], check=True)
    segs, _ = model().transcribe(wav, language="ar", beam_size=5, word_timestamps=True,
                                 vad_filter=False, condition_on_previous_text=False)
    words = [{"n": norm(w.word), "s": w.start + lo, "e": w.end + lo}
             for s in segs for w in (s.words or [])]
    os.remove(wav)
    want = "".join(first_words[:2])
    got = "".join(w["n"] for w in words if w["n"] and w["e"] <= cut - 0.35)
    if not want or not got:
        return []
    hits = []
    for i in range(0, max(1, len(got) - 1)):
        seg = got[i:i + len(want) + 2]
        if sim(want, seg) >= 0.8:
            hits.append({"want": want, "got": seg, "sim": round(sim(want, seg), 2)})
            break
    return hits

'''
s = s[:old_start] + new + s[old_end:]
s = s.replace('''        first = [w for w in exp.get(key, []) if w]
        hits = presence(p, t0, first[0], dur) if first else []''',
'''        first = [w for w in exp.get(key, []) if w]
        hits = presence(p, t0, first, dur) if first else []''')
open(p, "w").write(s)
print("presence upgraded")
