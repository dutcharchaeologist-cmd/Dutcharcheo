#!/bin/bash
# geef_vrij.sh SHOTS... : zet de huidige scènes in de vaste kopie en geeft deze shots vrij voor de berekening in volle kwaliteit
cd ../nieuw && python3 -I shotlijst.py > /dev/null && mkdir -p hdbron && for f in *.js index.html *.json;do cp -p "$f" hdbron/;done && for q in tex glb bin_ node_modules;do [ -e hdbron/$q ] || ln -s ../$q hdbron/$q;done && for s in "$@";do echo "$s" >> vrij.txt;done;wc -l < vrij.txt
