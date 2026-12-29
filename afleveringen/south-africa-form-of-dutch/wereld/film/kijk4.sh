#!/bin/bash
# kijk4.sh NAAM : vier aanzichten van een mens in een beeld m0.jpg
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); N=$1; H=${2:-.40}; K=${3:-.56}; rm -rf m0a m0b m0c m0d
f() { timeout 55 node render.js kijkmens $1 0 960 "$2" 2>&1 | grep -v "KLAAR\|^B\|gelad" | cut -c1-700; }
f m0a "L=$N&h=$H&d=${4:-1.35}&az=22" & f m0b "L=$N&h=$K&d=.42&az=8&ap=4&x=${5:-0}" & f m0c "L=$N&h=$H&d=${4:-1.35}&az=-60" & f m0d "L=$N&h=$H&d=${4:-1.35}&az=140&ap=3" & wait
/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python -c "
from PIL import Image
s=Image.new('RGB',(1920,1080))
for i,d in enumerate(('m0a','m0b','m0c','m0d')):
    try:s.paste(Image.open(d+'/00000.jpg'),((i%2)*960,(i//2)*540))
    except Exception as e:print(e)
s.save('m0.jpg',quality=90)"
