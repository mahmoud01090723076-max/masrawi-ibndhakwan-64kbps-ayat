p = "/downloads/work/first_file_gate.py"
s = open(p).read()
old_start = s.index("        want = exp.get(key, [])[:NCHECK]")
old_end = s.index("        res.append(")
new = '''        want = exp.get(key, [])[:NCHECK]
        # robust beginning check: compare letter strings (ASR merges short words)
        want_s = "".join(want)
        acc = ""
        for w in ws:
            acc += w
            if len(acc) >= len(want_s) + 4:
                break
        r = sim(want_s, acc[:len(want_s) + 4]) if want_s and acc else 0.0
        first_ok = r >= 0.7
        hits = sum(1 for e in want if any(sim(e, h) >= 0.45 for h in ws[:NCHECK + 2]))
        head = ws[:NCHECK + 2]
'''
s = s[:old_start] + new + s[old_end:]
s = s.replace('''                    "verdict": "ok" if (first_ok and hits >= max(2, len(want) - 1)) else "defect",''',
'''                    "head_sim": round(r, 3),
                    "verdict": "ok" if first_ok else "defect",''')
s = s.replace('out = f"{W}/reports/first_file_{p if \'p\' in dir() else 0}.json"',
              'out = f"{W}/reports/first_file_{targets and min(k[0] for k in targets)}_{max(k[0] for k in targets) if targets else 0}.json"')
open(p, "w").write(s)
print("gate patched")
