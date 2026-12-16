#!/bin/bash
# Fetch per-surah word data (all verses with words+page+line) into /downloads/work/qsurah/NNN.json
set -u
cd /downloads/work
mkdir -p qsurah
fetch() {
  s=$1; f=$(printf "qsurah/%03d.json" "$s")
  [ -s "$f" ] && return 0
  url="https://api.quran.com/api/v4/verses/by_chapter/$s?words=true&word_fields=text_uthmani,page_number,line_number,char_type_name&fields=text_uthmani&per_page=300"
  for try in 1 2 3; do
    if curl -sS --max-time 40 -o "$f.part" "$url" && jq -e '.verses|length>0' "$f.part" >/dev/null 2>&1; then
      mv "$f.part" "$f"; return 0
    fi
    sleep 1
  done
  rm -f "$f.part"; echo "FAIL $s" >&2; return 1
}
export -f fetch
seq 1 114 | xargs -P 6 -I{} bash -c 'fetch {}'
echo "done: $(ls qsurah | grep -c 'json$')"
