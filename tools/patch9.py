p = "/downloads/work/first_file_gate.py"
s = open(p).read()
old_start = s.index("        want = exp.get(key, [])[:NCHECK]")
old_end = s.index("        res.append(")
new = '''        want = exp.get(key, [])[:NCHECK]
        joined = "".join(ws[:4])

        def win_ok(w):
            if not w or not joined:
                return False
            for i in range(0, min(len(joined), len(w) + 4)):
                seg = joined[i:i + len(w) + 1]
                if sim(w, seg) >= 0.6:
                    return True
            return False
        first_ok = win_ok(want[0]) if want else False
        second_ok = win_ok(want[1]) if len(want) > 1 else True
        r = round(sim("".join(want), joined[:len("".join(want))]), 3)
        hits = sum(1 for w in want if win_ok(w))
        head = ws[:4]
'''
s = s[:old_start] + new + s[old_end:]
s = s.replace('''                    "verdict": "ok" if first_ok else "defect",''',
'''                    "verdict": "ok" if (first_ok and second_ok) else "defect",''')
open(p, "w").write(s)
print("patched")
