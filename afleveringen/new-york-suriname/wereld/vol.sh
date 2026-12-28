#!/bin/bash
# vol.sh BEELD [BEELD ...] : rekent losse volle beelden (1920x1080) met de huidige code naar keur_vol/, hoogstens twee tegelijk. beelden in een aanroep horen bij hetzelfde stuk
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); mkdir -p keur_vol blok
M=$(python3 -I -c "
import json
f=$1
print(next(m for m,a,b in json.load(open('$PWD/stukken.json')) if a<=f<b))"); L=$(echo "$@" | tr ' ' ',')
exec 9>blok/vol1; if ! flock -n 9; then exec 9>blok/vol2; flock 9; fi
timeout 170 node render.js $M keur_vol $L 1920 2>&1 | grep -v "^B\|KLAAR\|geladen"; for f in "$@"; do ls -la keur_vol/$(printf %05d $f).jpg | awk '{print $9}'; done
