#!/bin/bash
# Download missing page mp3s from archive.org direct server, verify size vs metadata, atomic mv.
set -u
cd /downloads/work
[ -s meta.json ] || curl -sS --max-time 60 -o meta.json https://archive.org/metadata/almasrawi-qiraat-ibndhakwan
S=$(jq -r .server meta.json); D=$(jq -r .dir meta.json)
mkdir -p pages
dl() {
  n=$1; nm=$(printf "Page_%03d.mp3" "$n"); f="pages/$nm"
  want=$(jq -r --arg n "$nm" '.files[]|select(.name==$n)|.size' /downloads/work/meta.json)
  if [ -f "$f" ] && [ "$(stat -c %s "$f")" = "$want" ]; then return 0; fi
  for try in 1 2 3; do
    if curl -sS --max-time 90 -o "$f.part" "https://$S$D/$nm"; then
      got=$(stat -c %s "$f.part")
      if [ "$got" = "$want" ]; then mv "$f.part" "$f"; return 0; fi
      echo "SIZE_MISMATCH $nm got=$got want=$want" >&2
    fi
    sleep 2
  done
  rm -f "$f.part"; echo "FAIL $nm" >&2; return 1
}
export -f dl; export S D
seq "${1:-1}" "${2:-604}" | xargs -P 6 -I{} bash -c 'dl {}'
echo "have: $(ls pages/*.mp3 2>/dev/null | wc -l)/604"
