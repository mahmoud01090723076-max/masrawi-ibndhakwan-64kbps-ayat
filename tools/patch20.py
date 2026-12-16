p = "/downloads/work/qtext_build2.py"
s = open(p).read()
old = "if a == 1 and s not in (1, 9) and (cur is None or cur[0] != (s, a)):"
new = "if a == 1 and s not in (1, 9) and (cur != (s, a)):"
assert old in s
s = s.replace(old, new)
open(p, "w").write(s)
print("fixed basmala trigger condition")
