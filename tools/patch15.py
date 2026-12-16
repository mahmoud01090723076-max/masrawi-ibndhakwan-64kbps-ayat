p = "/downloads/work/file_coverage_gate.py"
s = open(p).read()
s = s.replace('''def coverage(want, got):''', '''def chunk_coverage(want, got, n=4):
    """Coverage per quarter of the expected text (long ayahs dilute whole-text coverage)."""
    if not want:
        return [1.0]
    size = max(1, len(want) // n)
    out = []
    for k in range(0, len(want), size):
        part = want[k:k + size]
        out.append(coverage(part, got))
    return out


def coverage(want, got):''')
s = s.replace('''        rows.append({"key": f["key"], "cov": round(coverage(want, got), 3),
                     "want_n": len(want), "got_n": len(got), "segs": f["segs"]})''',
'''        chunks = chunk_coverage(want, got)
        rows.append({"key": f["key"], "cov": round(coverage(want, got), 3),
                     "min_chunk": round(min(chunks), 3), "chunks": [round(c, 2) for c in chunks],
                     "want_n": len(want), "got_n": len(got), "segs": f["segs"]})''')
open(p, "w").write(s)
print("chunked")
