# tools — خط أنابيب تقسيم المصحف آية آية

تشغيل من `/downloads/work` (المستودع في `/downloads/repo`).

## مرة واحدة
```bash
pip install faster-whisper
tools vault write-file --name "GitHub token" --key password --return-channel whatsapp
# احفظ المفتاح في credential helper:
printf 'https://x-access-token:%s@github.com\n' "$(cat /home/sandbox/.vault/github-token-*/password)" \
  > /home/sandbox/.vault/git-creds && chmod 600 /home/sandbox/.vault/git-creds
git config --global credential.helper 'store --file=/home/sandbox/.vault/git-creds'
git clone https://github.com/mahmoud01090723076-max/masrawi-ibndhakwan-64kbps-ayat.git /downloads/repo
mkdir -p /downloads/work && cp /downloads/repo/tools/* /downloads/work/
```

## لكل نطاق سور
```bash
cd /downloads/work
bash fetch_surahs.sh                 # نص القرآن كلمة-كلمة (114 سورة) → qsurah/
bash dl_pages.sh 1 604               # الصفحات → pages/ (فحص حجم مقابل الميتاداتا)
python3 qtext_build2.py              # عناصر كل صفحة → exp/
python3 asr_pages.py 1 604 100       # تفريغ (كرّر الأمر لحد ما يخلص؛ يتخطى المتفَرَّغ)
python3 align.py 1 604               # محاذاة وحدود → aligned/
python3 build_surah.py N             # بناء سورة → out/ + reports/build_NNN.json
python3 release.py N --branch=w2     # بوابات + manifest/gates/verify + commit + push
```

ملاحظات:
- أمر bash أقصاه 120 ثانية، والجولة ~35 دقيقة. كرّر `asr_pages.py` (ميزانية 100ث لكل نداء) — يتخطى الموجود.
- التفريغ ~16 ثانية للصفحة على نواة واحدة (~2.5 ساعة للمصحف). التوازي داخل صندوق واحد أبطأ 7× — متعملوش.
- `build_surah.py` يقرأ من `aligned/` و`exp/`، فيحتاج الصفحات التي تلمس السورة (بما فيها صفحة مشتركة مع السورة السابقة/التالية).
- أول ملف في السورة يبدأ 0.0، وآخر آية تقف عند بسملة السورة التالية أو نهاية الصفحة.
- كل ملف mp3: 64kbps CBR، 22050Hz stereo، −19 LUFS، TP ≤ −1.5.
