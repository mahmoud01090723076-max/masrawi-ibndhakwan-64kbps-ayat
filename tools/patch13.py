p = "/downloads/work/release_gate.py"
s = open(p).read()
s = s.replace('''def presence(page, cut, first_words, dur):''', '''def presence(page, cut, first_words, dur, prev_tail=None):''')
s = s.replace('''    hits = []
    for i in range(0, max(1, len(got) - 1)):
        seg = got[i:i + len(want) + 2]
        if sim(want, seg) >= 0.8:
            hits.append({"want": want, "got": seg, "sim": round(sim(want, seg), 2)})
            break
    return hits''',
'''    hits = []
    for i in range(0, max(1, len(got) - 1)):
        seg = got[i:i + len(want) + 2]
        if sim(want, seg) >= 0.8:
            hits.append({"want": want, "got": seg, "sim": round(sim(want, seg), 2), "mode": "two"})
            break
    if not hits and first_words and len(first_words[0]) >= 4:
        w1 = first_words[0]
        tail = prev_tail or []
        if w1 not in tail:
            for i in range(0, max(1, len(got) - 1)):
                seg = got[i:i + len(w1) + 2]
                if sim(w1, seg) >= 0.85:
                    hits.append({"want": w1, "got": seg, "sim": round(sim(w1, seg), 2), "mode": "one"})
                    break
    return hits''')
s = s.replace('''        first = [w for w in exp.get(key, []) if w]
        hits = presence(p, t0, first, dur) if first else []''',
'''        first = [w for w in exp.get(key, []) if w]
        idx = files.index(r) if r in files else -1
        prev_tail = []
        if idx > 0:
            prev_tail = [w for w in exp.get(files[idx - 1]["key"], []) if w][-3:]
        hits = presence(p, t0, first, dur, prev_tail) if first else []''')
open(p, "w").write(s)
print("ok")
