# STATE — فرع w2 (السور 015-114)

النطاق: سور 015-114، صفحات 262-604 (343 صفحة، 403 صفحة-سورة، 4541 ملف متوقع).
الوكيل الأساسي: 001-014 على `main`.

## حالة
- صفحات محمّلة: 343/343 (فحص حجم مقابل ميتاداتا archive.org).
- تفريغ faster-whisper base/beam1/1 thread: جارٍ.
- نص القرآن: quran.com v4 by_chapter (كلمات + page_number + line_number) للسور 15-114 → `qtext/` + `exp/_surah_pages.json`.
- مبني ومسلَّم: 015 (100 ملف، كل البوابات ناجحة، −19.0±0.1 LUFS).

## فروق عن خط main (في tools/ على w2)
1. `build_surah.py`: تطبيع loudnorm → **ربح ثابت** مقاس (measure wav → gain → measure mp3 → تصحيح تكراري حتى ±0.03). loudnorm الخطي القديم كان يترك 10% من الملفات القصيرة على −19.1..−19.6 (فرق 0.6 LU > عتبة 0.3). الآن الفرق 0.1 LU، وأسرع (0.5ث/ملف بدل 0.87).
2. `build_surah.py`: بوابة `BLOCKED_SUM` — لكل صفحة في السورة نسبة exp_words/asr_words لازم تكون 0.5..2.0 وإلا السورة تتوقف. بتمسك أي إزاحة شريحة من نوع wmap.
3. `align.py`: يسجّل `ratio` لكل صفحة (exp_words/asr_words).
4. `release.py`: يقبل تأكيد التفريغ المعزول (`reports/iso_NNN.json`) لعنصر recall<0.65 — العنصر يبقى cut_defect إلا لو التفريغ المعزول طلّع ≥75% من كلمات العنصر.
5. `release.py`: `ayah_counts()` بيتخطى السور غير الموجودة في `qsurah/` (كل وكيل عنده نطاقه).
6. `iso_check.py`: تفريغ معزول (beam=5) لأي عنصر recall<0.65 → `reports/iso_NNN.json`.
7. `gen_qtext.py`: بناء `qtext/page_NNN.json` من `qsurah/` (بدل fetch_qtext.sh).
8. `ckpt.sh`: حفظ حالة التفريغ/المحاذاة كـ tarball على فرع `w2-state` (الساندبوكس بيعمل restart).

## قياسات
- تفريغ: ~16ث/صفحة (نواة واحدة) → 343 صفحة ≈ 90 دقيقة.
- محاذاة: 0.3ث/صفحة. بناء: 0.5ث/ملف → نطاقي ≈ 40 دقيقة ffmpeg.
