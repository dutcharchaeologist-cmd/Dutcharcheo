#!/bin/bash
# klas opnieuw, met een mond die kan voorlezen (uitvoer in af3)
P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/mens
printf '%s\n' leraar k2 k1 k3 k4 k5 k8 k7 k6 | MENSUIT=af3 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 12 xargs -P 2 -n 1 $P klasmens.py > k5.log 2>&1
echo KLAAR >> k5.log
