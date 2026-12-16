p = "/downloads/work/release_gate.py"
s = open(p).read()
# skip muqatta'at items entirely (excluded from recall/ratio thresholds by project rules)
s = s.replace('''    flagged = [r for r in rows''', '''    muq = set()
    for f in sorted(os.listdir(f"{W}/exp")):
        if f.startswith("page_"):
            for it in json.load(open(f"{W}/exp/{f}"))["items"]:
                if it.get("muqatta"):
                    muq.add(it["key"])
    rows = [r for r in rows if r["key"] not in muq]
    flagged = [r for r in rows''')
open(p, "w").write(s)
print("muqatta excluded from coverage gate")
