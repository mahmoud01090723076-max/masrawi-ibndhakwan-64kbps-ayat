import re
p = "/downloads/repo/STATE.md"
s = open(p).read()
add = """
## اختبار التحكم على البوابات (2026-12-16، جولة 4)
`tools/control3.py` + `control4.py`: بيزحزحوا حدّ ملف بمقدار معروف في نسخة من الخطة ويشوفوا البوابة بتوقف ولا لأ.
النتيجة:
- gate1_contiguity: بيمسك تداخل +12ث وبيمسك فجوة 3ث ✓
- gate2_duration (covered vs env من الـsegs): بيمسك نقص تغطية صفحة ✓
- spec_level: بيمسك −19.9 ✓ | gate5_text: بيمسك ملف ناقص ✓ | gate6_size: بيمسك صفر بايت ✓
- **blocked_sum: ميت حاليًا** — `page_lengths()` بترجع قاموس فاضي (سببها على الأرجح مدخل في metadata.files من غير `length` بيرمي KeyError فالـexcept بيرجع {}). لازم يتصلح ويُعاد تشغيل الاختبار قبل الاعتماد عليه. سورة 002 اتسلّمت و`blocked_sum.ok=true` وقتها كانت البوابة ميتة، فالسورة محتاجة إعادة تحقق بعد الإصلاح.
- الدرس: أي بوابة لازم تعدّي اختبار زحزحة قبل ما تُعتبر شغالة.
"""
if "اختبار التحكم" not in s:
    s = s.rstrip() + "\n" + add
open(p, "w").write(s)
print("state ok")
