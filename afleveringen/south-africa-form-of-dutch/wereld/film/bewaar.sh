#!/bin/bash
# bouwcode naar de map op GitHub: alleen code, geen stem, geen scans, geen geluiden
R=/home/user/Dutcharcheo/afleveringen/south-africa-form-of-dutch; F=/tmp/claude-0/s/482401277063/scratchpad/kaap
cd $F/film && cp -f kern.js dingen.js water.js land.js figlaad.js klas.js hut.js fortland.js kamer.js plein.js zee.js plan_zee.js bekijkbaan.js meetklas.js kijkfig.js render.js index.html reken.sh bewaar.sh vel.py keur.py mengen.py cues.py plakken.py stukken.py teksten.py prep_*.py $R/wereld/film/ 2>/dev/null
for x in keuken.js moskee.js paarl.js staat.js slot.js; do [ -f $x ] && cp -f $x $R/wereld/film/; done
cp -f $F/voice/stemz.py $R/wereld/film/; cp -f $F/figuur/{figuur.py,klas.py,tien.py,volk.py,alles.sh} $R/wereld/figuur/
