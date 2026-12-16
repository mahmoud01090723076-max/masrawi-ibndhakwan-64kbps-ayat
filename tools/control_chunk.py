import copy, json, statistics, sys
sys.path.insert(0, "/downloads/work")
import file_coverage_gate as F

W = "/downloads/work"
S = 2
exp = F.expected()
files = [f for f in json.load(open(f"{W}/reports/build_{S:03d}.json"))["files"] if f.get("size")]

# pick the longest ayahs (where whole-text coverage is weakest)
rows = F.evaluate(S, files, exp, {})
rows.sort(key=lambda r: -r["want_n"])
long_keys = {r["key"] for r in rows[:8]}
print("longest:", [(r["key"], r["want_n"], r["cov"], r["min_chunk"]) for r in rows[:5]])

def shift_test(key, shift):
    fs = copy.deepcopy(files)
    i = next(k for k, f in enumerate(fs) if f["key"] == key)
    if len(fs[i]["segs"]) != 1:
        return None
    p, a, b = fs[i]["segs"][0]
    fs[i]["segs"][0] = [p, a + shift, b]
    fs[i - 1]["segs"][-1] = [p, fs[i - 1]["segs"][-1][1], a + shift]
    r = [x for x in F.evaluate(S, fs, exp, {}) if x["key"] == key][0]
    return r

for key in sorted(long_keys)[:4]:
    base = [r for r in rows if r["key"] == key][0]
    s3 = shift_test(key, 3.0)
    s03 = shift_test(key, 0.3)
    print(json.dumps({"key": key, "want_n": base["want_n"],
                      "cov": [base["cov"], s3 and s3["cov"], s03 and s03["cov"]],
                      "min_chunk": [base["min_chunk"], s3 and s3["min_chunk"], s03 and s03["min_chunk"]]},
                     ensure_ascii=False))
