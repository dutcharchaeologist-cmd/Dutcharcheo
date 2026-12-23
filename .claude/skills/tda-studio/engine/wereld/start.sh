#!/bin/bash
# Zet de wereldstijl klaar in een werkmap: bash start.sh /absoluut/pad/werkmap
set -e; H=$(cd "$(dirname "$0")" && pwd); W=${1:?geef een absoluut pad naar de werkmap}; case $W in /*) ;; *) echo "gebruik een absoluut pad"; exit 1;; esac
[ -e "$W/wereld/film/plan.js" ] && { echo "hier staat al een film: kies een andere werkmap"; exit 1; }
mkdir -p "$W"/wereld/film/tex "$W"/tafel/snd "$W"/voice "$W"/verf
cp "$H"/{wereld.js,plan.js,render.js,index.html,mont4.py,mont_hd.py,film_hd.sh,hervat_hd.sh,schip.glb} "$W/wereld/film/"; cp "$H"/{mont,mix,mixvol,mixlos,stem}.py "$W/tafel/"
cp "$H/../../templates/EBGaramond-Italic.ttf" "$W/verf/"; cp "$H/../../templates/EBGaramond-Italic.ttf" "$W/wereld/film/tex/"
sed -i "s#WERKMAP#$W#g" "$W"/wereld/film/*.py "$W"/wereld/film/*.sh "$W"/tafel/*.py
echo "klaar: $W"
