#!/usr/bin/env python3
"""Build exact per-page expected word lists from per-surah word data.
Global word stream -> group by page_number -> items (consecutive runs of a verse key).
Basmala inserted as item SSS000 before verse S:1 (S not in 1,9) on its page.
Output: /downloads/work/exp/page_NNN.json ; also /downloads/work/exp/_surah_pages.json
"""
import json, os, sys
from qtext_build import norm

W = "/downloads/work"
OUT = f"{W}/exp"
os.makedirs(OUT, exist_ok=True)
BASMALA_RAW = ["بِسْمِ", "ٱللَّهِ", "ٱلرَّحْمَٰنِ", "ٱلرَّحِيمِ"]
MUQ = {"الم", "المص", "كهيعص", "طه", "طسم", "طس", "يس", "ص", "حم", "عسق", "ق", "ن", "حمعسق", "طسمر"}

def main():
    words = []   # (page, surah, ayah, raw)
    for s in range(1, 115):
        d = json.load(open(f"{W}/qsurah/{s:03d}.json"))
        for v in d["verses"]:
            sk, ak = v["verse_key"].split(":")
            for w in v.get("words", []):
                if w.get("char_type_name") == "end":
                    continue
                if not norm(w["text_uthmani"]):
                    continue  # waqf mark / pure diacritics: not a word
                words.append((int(w["page_number"]), int(sk), int(ak), w["text_uthmani"],
                              int(w.get("line_number") or 0)))
    pages = {}
    for pg, s, a, raw, line in words:
        pages.setdefault(pg, []).append((s, a, raw, line))
    surah_pages = {}
    for pg in sorted(pages):
        items = []
        cur = None
        for s, a, raw, line in pages[pg]:
            if a == 1 and s not in (1, 9) and (cur is None or cur[0] != (s, a)):
                # basmala right before the first word of this surah on this page
                if items and items[-1]["key"] == f"{s:03d}000":
                    pass
                else:
                    items.append({"key": f"{s:03d}000", "kind": "basmala",
                                  "words": [{"raw": x, "norm": norm(x)} for x in BASMALA_RAW],
                                  "muqatta": False})
            if cur != (s, a):
                cur = (s, a)
                raws = [raw]
                # gather the rest of this verse on this page
                items.append({"key": f"{s:03d}{a:03d}", "kind": "ayah", "words": None,
                              "muqatta": len(raw) <= 5 and norm(raw) in MUQ})
                items[-1]["words"] = [{"raw": raw, "norm": norm(raw)}]
                surah_pages.setdefault(s, set()).add(pg)
            else:
                items[-1]["words"].append({"raw": raw, "norm": norm(raw)})
        # merge adjacent items with same key (verse split across two pages never merges here)
        json.dump({"page": pg, "items": items}, open(f"{OUT}/page_{pg:03d}.json", "w"),
                  ensure_ascii=False, indent=1)
    json.dump({str(k): sorted(v) for k, v in surah_pages.items()},
              open(f"{OUT}/_surah_pages.json", "w"), indent=1)
    tot = sum(len(json.load(open(f"{OUT}/page_{p:03d}.json"))["items"]) for p in sorted(pages))
    print(json.dumps({"pages": len(pages), "items": tot, "words": len(words)}))

if __name__ == "__main__":
    main()
