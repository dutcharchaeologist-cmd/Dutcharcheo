#!/bin/bash
# vol_tempo.sh MODULE... : camerasnelheid opnieuw meten voor deze hoofdstukken
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g)
for M in "$@"; do read A B < <(python3 -I -c "
import json
for m,a,b in json.load(open('$PWD/stukken.json')):
    if m=='$M':print(a,b)"); nice -n 5 node tempo.js $M $A $B; done
