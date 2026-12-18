import json, copy, sys
sys.path.insert(0, "/downloads/work")
import release as R

W = "/downloads/work"
S = 2
rep = json.load(open(f"{W}/reports/build_{S:03d}.json"))
files = [f for f in rep["files"] if f.get("size")]
counts = R.ayah_counts()

def show(tag, mut):
    fs = copy.deepcopy(files)
    mut(fs)
    g = R.gates(S, fs, counts)["surahs"][str(S)]
    vals = {k: (v["ok"] if isinstance(v, dict) else v) for k, v in g.items()}
    print(tag, json.dumps(vals))
    if "gate1_contiguity" in g:
        print("   gap:", g["gate1_contiguity"]["max_gap_or_overlap_s"],
              "g2:", g["gate2_duration"], "bsum:", g["blocked_sum"]["page_issues"][:2])

show("baseline", lambda fs: None)

def shift12(fs):
    p, a, b = fs[6]["segs"][0]
    fs[6]["segs"][0] = [p, a + 12, b]
show("shift+12", shift12)

def zero(fs):
    fs[6]["size"] = 0
show("zero_byte", zero)
print("file6:", files[6]["key"], files[6].get("size"), files[6]["segs"])
