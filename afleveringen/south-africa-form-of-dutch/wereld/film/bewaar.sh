#!/bin/bash
# bouwcode naar de map op GitHub: alleen code, geen stem, geen scans, geen geluiden
R=/home/user/Dutcharcheo/afleveringen/south-africa-form-of-dutch; F=/tmp/claude-0/s/482401277063/scratchpad/kaap
cd $F/film && cp -f kern.js dingen.js water.js land.js figlaad.js klas.js hut.js fortland.js kamer.js plein.js zee.js plan_zee.js bekijkbaan.js meetklas.js kijkfig.js render.js index.html reken.sh bewaar.sh vel.py keur.py mengen.py cues.py plakken.py stukken.py teksten.py prep_*.py $R/wereld/film/ 2>/dev/null
for x in maak_echt.py hut2.js fortland2.js kamer2.js plein2.js keuken2.js poster.sh werk.py lever.sh vergelijk.sh campunt.js geluidslijst.py figlaad_echt.js keuken.js moskee.js paarl.js staat.js slot.js maak_klas2.py maak_klas3.py klas2.js klas3.js zee2.js zeewater.glsl plan_duik.js plan_zee2.js menslaad.js menslaad3.js kijkmens.js kijk4.sh snel.js reeks.sh mengen2.py meetgeluid.py cues2.py cues3.py plakken2.py teksten2.py teksten3.py stukken2.py stukken3.py proefbeeld.py vellen.py; do [ -f $x ] && cp -f $x $R/wereld/film/; done
cp -f $F/voice/stemz.py $R/wereld/film/; cp -f $F/figuur/{figuur.py,klas.py,tien.py,volk.py,alles.sh} $R/wereld/figuur/
mkdir -p $R/wereld/mens; cp -f $F/mens/{mh.py,houding.py,stof.py,maak.py,kleerkast.py,klasmens.py,tienmens.py,volkmens.py,kleding.py,haar.py,bouw_volk.sh,bouw_laag.sh,bouw_mond.sh} $R/wereld/mens/
