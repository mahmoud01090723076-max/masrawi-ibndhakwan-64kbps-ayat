import re
p = "/downloads/work/build_surah.py"
s = open(p).read()
old_start = s.index("def measure(path):")
old_end = s.index("def loudnorm_encode(")
new = '''def measure(path):
    """Integrated loudness + true peak of an mp3, via loudnorm pass1 (robust)."""
    p = run(["ffmpeg", "-y", "-v", "info", "-i", path,
             "-af", "loudnorm=I=-19:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = re.search(r"\\{[^{}]*\\"input_i\\"[^{}]*\\}", p.stderr, re.S)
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
    i = re.search(r"I:\\s+(-?[\\d.]+) LUFS", tail)
    tp = re.search(r"Peak:\\s+(-?[\\d.]+) dBFS", tail)
    return (float(i.group(1)) if i else None), (float(tp.group(1)) if tp else None)

'''
s = s[:old_start] + new + s[old_end:]
s = s.replace("    for _ in range(2):", "    for _ in range(3):")
open(p, "w").write(s)
print("patched measure")
