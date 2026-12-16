import json
sp = json.load(open("/downloads/work/exp/_surah_pages.json"))
tot = 0
seen = set()
rows = []
for s in range(1, 115):
    pg = sp[str(s)]
    seen |= set(pg)
    rows.append((s, min(pg), max(pg), len(pg)))
cum = 0
print("surah  pages  cum_pages")
for s, a, b, n in rows:
    cum += n
    if s in (1, 5, 10, 15, 17, 18, 20, 25, 30, 35, 39, 40, 45, 50, 60, 70, 80, 90, 100, 110, 114):
        print(f"{s:3d}  {a:3d}-{b:3d}  {cum:4d}")
print("total page-slots", cum, "unique pages", len(seen))
