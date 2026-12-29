#!/bin/bash
cd ../echt
for n in "$@";do timeout 100 nice -n 19 ${PY:-python3} papierprep.py $n > lang/$n.log 2>&1 && echo "$n klaar" || echo "$n MIS $(tail -n1 lang/$n.log)";done
