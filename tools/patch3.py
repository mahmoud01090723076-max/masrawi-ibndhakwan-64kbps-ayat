import re
# 1) norm: rasm fix BEFORE letter mapping (ة still present)
p = "/downloads/work/qtext_build.py"
s = open(p).read()
s = s.replace('''def norm(s: str) -> str:
    s = DIAC.sub("", s)
    s = (s.replace("\\u0671", "ا")''', '''def norm(s: str) -> str:
    s = DIAC.sub("", s)
    # rasm (Uthmani) spellings -> modern, before ة->ه mapping
    if s.endswith("وة"):
        s = s[:-2] + "اة"
    s = s.replace("ربوا", "ربا")
    s = (s.replace("\\u0671", "ا")''')
s = s.replace('''    s = re.sub(r"[^\\u0621-\\u064a]", "", s)
    # rasm (Uthmani) spellings -> modern
    if s.endswith("وة"):
        s = s[:-2] + "اة"
    s = s.replace("ربوا", "ربا")
    return s''', '''    s = re.sub(r"[^\\u0621-\\u064a]", "", s)
    return s''')
open(p, "w").write(s)
print("norm patched:", "before ة" in s or s.count("endswith"))

# 2) qtext_build2: drop empty-norm words (waqf marks / pure marks)
p = "/downloads/work/qtext_build2.py"
s = open(p).read()
s = s.replace('''                if w.get("char_type_name") == "end":
                    continue''', '''                if w.get("char_type_name") == "end":
                    continue
                if not norm(w["text_uthmani"]):
                    continue  # waqf mark / pure diacritics: not a word''')
open(p, "w").write(s)
print("qtext_build2 patched")
