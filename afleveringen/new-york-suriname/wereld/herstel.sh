#!/bin/bash
# herstel.sh STUK:AANTAL... : wacht tot de verse beelden in hd_STUK_v er zijn, voegt ze in en zet daarna de tekst op dat hoofdstuk
cd "$(dirname "$0")"; P=${PY:-python3}
for q in "$@"; do m=${q%%:*}; n=${q##*:}
 until [ "$(ls hd_${m}_v 2>/dev/null | grep -c jpg)" -ge "$n" ]; do sleep 10; [ -z "$(pgrep -f 'pool5.sh 4 rij2.txt')" ] && { echo "pool gestopt"; exit 1; }; done; sleep 4
 nice -n 6 python3 lapauto.py $m hd_${m}_v || exit 1
 nice -n 12 $P afwerken.py $m 18; echo "$(date +%T) $m helemaal klaar"
done
