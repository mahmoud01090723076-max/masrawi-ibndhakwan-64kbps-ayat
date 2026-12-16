import re
p = "/downloads/repo/STATE-001-009.md"
s = open(p).read()
s = s.replace("- قيد البناء: 004 (177 ملف متوقّع).", "- مسلَّم: 004 (177 ملف). قيد البناء: 005 (121 ملف متوقّع، اتبنى 56).")
s = s.replace("- لم يبدأ: 005-009.", "- لم يبدأ: 006-009.")
if "pagerr" not in s:
    s += "\n- تصحيحات صفحات (pagerr.json): 003070→59، 005077→121، 005083→122، 005090→123.\n"
open(p, "w").write(s)
print("state updated")
