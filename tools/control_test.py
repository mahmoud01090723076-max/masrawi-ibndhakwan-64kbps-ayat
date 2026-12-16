import json, copy, sys
sys.path.insert(0, "/downloads/work")
import release as R

W = "/downloads/work"
S = 2
rep = json.load(open(f"{W}/reports/build_{S:03d}.json"))
files = [f for f in rep["files"] if f.get("size")]
counts = R.ayah_counts()
meta = R.page_lengths()

def run(tag, mut, expect_ok=False):
    fs = copy.deepcopy(files)
    mut(fs)
    g = R.gates(S, fs, counts)["surahs"][str(S)]
    dead = []
    for k, v in g.items():
        if isinstance(v, dict) and "ok" in v:
            if v["ok"] is not expect_ok:
                dead.append(k)
    print(f"{tag}: all_pass={g['all_pass']} dead/wrong={dead}")
    return g

# baseline
run("baseline", lambda fs: None, True)

# 1) contiguity: shift one file's start by +12s inside the same page
def shift12(fs):
    p, a, b = fs[6]["segs"][0]
    fs[6]["segs"][0] = (p, a + 12, b)
run("shift_start_+12s", shift12)

# 2) duration: stretch one file by +12s (dur field) -> covered vs env mismatch
def stretch(fs):
    fs[6]["dur"] += 12
run("stretch_dur_+12s", stretch)

# 3) spec level: one file far off target
def loud(fs):
    fs[6]["lufs"] = -19.9
run("lufs_-19.9", loud)

# 4) file count: drop one file
def drop(fs):
    fs.pop(6)
run("missing_file", drop)

# 5) zero byte
def zero(fs):
    fs[6]["size"] = 0
run("zero_byte", zero)

# 6) blocked_sum: shift a boundary on a fully owned page by +12s
def shift_page(fs):
    al = json.load(open(f"{W}/aligned/page_002.json"))
    fs[2]["segs"][0] = (2, fs[2]["segs"][0][1] + 12, fs[2]["segs"][0][2])
    fs[2]["dur"] += 12
run("blocked_sum_shift", shift_page)

# 7) real values should pass on the actual plan
g = R.gates(S, files, counts)["surahs"][str(S)]
print("real gates:", {k: v["ok"] for k, v in g.items() if isinstance(v, dict) and "ok" in v})
