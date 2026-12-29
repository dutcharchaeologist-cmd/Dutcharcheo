#!/bin/bash
# reeks.sh namen... : schilderijen een voor een klaarmaken, rustig op de achtergrond
cd ../echt
for n in "$@";do timeout 280 nice -n 19 ${PY:-python3} relief.py $n > lang/$n.log 2>&1 && echo "$n klaar" || echo "$n MIS $(tail -n1 lang/$n.log)";done
