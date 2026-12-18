#!/usr/bin/env python3
"""Build expected item lists per page from quran.com word data.
Output: /downloads/work/exp/page_NNN.json  {page, items:[{key,kind,words:[{raw,norm}],muqatta}]}
Basmala is inserted as item SSS000 for surahs that open on that page (except 1 and 9).
"""
import json, os, re, sys

W = "/downloads/work"
OUT = f"{W}/exp"
os.makedirs(OUT, exist_ok=True)

BASMALA_RAW = ["بِسْمِ", "ٱللَّهِ", "ٱلرَّحْمَٰنِ", "ٱلرَّحِيمِ"]

DIAC = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640\u06df-\u06e8\u08d3-\u08ff\ufeff\u200f\u200e]")

def norm(s: str) -> str:
    s = DIAC.sub("", s)
    # rasm (Uthmani) spellings -> modern, before ة->ه mapping
    if s.endswith("وة"):
        s = s[:-2] + "اة"
    s = s.replace("ربوا", "ربا")
    s = (s.replace("\u0671", "ا").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
          .replace("ى", "ي").replace("ئ", "ي").replace("ؤ", "و").replace("ة", "ه")
          .replace("ء", ""))
    s = re.sub(r"[^\u0621-\u064a]", "", s)
    return s

def load_page(n):
    return json.load(open(f"{W}/qtext/page_{n:03d}.json"))["verses"]

def verses_words(v):
    return [w for w in v.get("words", []) if w.get("char_type_name") != "end"]

def build(n):
    out = f"{OUT}/page_{n:03d}.json"
    if os.path.exists(out):
        return json.load(open(out))
    verses = load_page(n)
    items = []
    for v in verses:
        ws = [w for w in verses_words(v) if w.get("page_number") == n]
        if not ws:
            continue
        key = v["verse_key"]
        s, a = key.split(":")
        s, a = int(s), int(a)
        if a == 1 and s not in (1, 9):
            first_line = min(w.get("line_number") or 99 for w in verses_words(v))
            if first_line > 1:
                items.append({"key": f"{s:03d}000", "kind": "basmala",
                              "words": [{"raw": x, "norm": norm(x)} for x in BASMALA_RAW],
                              "muqatta": False})
        raw = [w["text_uthmani"] for w in ws]
        muq = len(ws) <= 5 and all(len(norm(x)) <= 2 or norm(x) in ("الم", "المص", "كهيعص", "طه", "طسم", "طس", "يس", "ص", "حم", "عسق", "ق", "ن", "حمعسق") for x in raw)
        items.append({"key": f"{s:03d}{a:03d}", "kind": "ayah",
                      "words": [{"raw": x, "norm": norm(x)} for x in raw],
                      "muqatta": bool(muq)})
    rec = {"page": n, "items": items}
    json.dump(rec, open(out, "w"), ensure_ascii=False, indent=1)
    return rec

if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    n_items = 0
    for n in range(a, b + 1):
        if not os.path.exists(f"{W}/qtext/page_{n:03d}.json"):
            print("missing qtext", n, file=sys.stderr); continue
        r = build(n)
        n_items += len(r["items"])
    print(json.dumps({"pages": b - a + 1, "items": n_items}))
