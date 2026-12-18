import json, subprocess
repo = "/downloads/repo"
out = subprocess.run(["git", "ls-tree", "-r", "-l", "--name-only", "HEAD"], cwd=repo,
                     capture_output=True, text=True).stdout.split()
# get sizes too
raw = subprocess.run(["git", "ls-tree", "-r", "-l", "HEAD"], cwd=repo, capture_output=True, text=True).stdout
sizes = {}
for line in raw.splitlines():
    parts = line.split(None, 4)
    if len(parts) == 5 and parts[4].endswith(".mp3"):
        sizes[parts[4]] = int(parts[3])
print("mp3 files:", len(sizes), "zero-byte:", [k for k, v in sizes.items() if v == 0][:5])
# expected per surah
counts = {}
for s in range(1, 115):
    counts[s] = len(json.load(open(f"/downloads/work/qsurah/{s:03d}.json"))["verses"])
missing = []
for s in range(1, 115):
    exp = counts[s] + (0 if s in (1, 9) else 1)
    got = [k for k in sizes if k.startswith(f"{s:03d}")]
    if len(got) != exp:
        missing.append((s, len(got), exp))
print("surahs with wrong file count:", missing)
print("total expected:", sum(counts.values()) + 112)
# gaps in keys
import collections
bad = []
for s in range(1, 115):
    aya = counts[s]
    want = {f"{s:03d}{a:03d}" for a in range(1, aya + 1)}
    if s not in (1, 9):
        want.add(f"{s:03d}000")
    got = {k[:-4] for k in sizes if k.startswith(f"{s:03d}")}
    if want - got:
        bad.append((s, sorted(want - got)[:3]))
print("missing keys:", bad[:5])
