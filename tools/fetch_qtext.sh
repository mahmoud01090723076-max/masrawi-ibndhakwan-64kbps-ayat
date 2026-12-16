#!/bin/bash
# Fetch per-page word data from quran.com v4 into /downloads/work/qtext/page_NNN.json
set -u
cd /downloads/work
mkdir -p qtext
fetch() {
  n=$1; f=$(printf "qtext/page_%03d.json" "$n")
  [ -s "$f" ] && return 0
  url="https://api.quran.com/api/v4/verses/by_page/$n?words=true&word_fields=text_uthmani,page_number,line_number,char_type_name&fields=text_uthmani&per_page=50"
  for try in 1 2 3; do
    if curl -sS --max-time 25 -o "$f.part" "$url" && jq -e '.verses|length>0' "$f.part" >/dev/null 2>&1; then
      mv "$f.part" "$f"; return 0
    fi
    sleep 1
  done
  rm -f "$f.part"; echo "FAIL $n" >&2; return 1
}
export -f fetch
seq 1 604 | xargs -P 6 -I{} bash -c 'fetch {}'
echo "done: $(ls qtext | grep -c '^page_')"
