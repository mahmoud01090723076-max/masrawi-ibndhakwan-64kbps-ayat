import json, copy, sys
sys.path.insert(0, "/downloads/work")
import importlib
import release as R
importlib.reload(R)

W = "/downloads/work"
S = 2
rep = json.load(open(f"{W}/reports/build_{S:03d}.json"))
files = [f for f in rep["files"] if f.get("size")]
counts = R.ayah_counts()

def vals(fs):
    g = R.gates(S, fs, counts)["surahs"][str(S)]
    return {k: (v["ok"] if isinstance(v, dict) else v) for k, v in g.items() if k != "continuous_cuts"}

base = vals(copy.deepcopy(files))
print("baseline:", json.dumps(base))

def case(tag, mut, want):
    fs = copy.deepcopy(files)
    mut(fs)
    v = vals(fs)
    tripped = [k for k in want if v.get(k) is not False]
    print(f"{tag}: tripped={ {k: v.get(k) for k in want} } -> {'OK' if not tripped else 'DEAD:'+str(tripped)}")

# overlap: extend one file's end by 12s on same page
def overlap(fs):
    i = next(i for i, f in enumerate(fs) if len(f["segs"]) == 1)
    p, a, b = fs[i]["segs"][0]
    fs[i]["segs"][0] = [p, a, b + 12]
case("overlap_+12", overlap, ["gate1_contiguity"])

# gap: pull one file's start forward by 3s (prev end stays)
def gap3(fs):
    i = next(i for i, f in enumerate(fs) if len(f["segs"]) == 1 and i > 0
             and fs[i - 1]["segs"][-1][0] == f["segs"][0][0])
    p, a, b = fs[i]["segs"][0]
    fs[i]["segs"][0] = [p, a + 3, b]
    fs[i]["dur"] -= 3
case("gap_3s", gap3, ["gate1_contiguity"])

# page coverage: shrink the surah's coverage on a fully owned page by 12s
def shave(fs):
    al = json.load(open(f"{W}/aligned/page_004.json"))
    for f in fs:
        for j, (p, a, b) in enumerate(f["segs"]):
            if p == 4 and j == 0:
                f["segs"][j] = [p, a, max(a, b - 12)]
                f["dur"] -= 12
                return
case("shave_page_12s", shave, ["blocked_sum", "gate2_duration"])

# loudness
case("lufs_-19.9", lambda fs: fs[6].__setitem__("lufs", -19.9), ["spec_level"])
# count
case("missing_file", lambda fs: fs.pop(6), ["gate5_text"])
# zero byte
case("zero_byte", lambda fs: fs[6].__setitem__("size", 0), ["gate6_size"])
