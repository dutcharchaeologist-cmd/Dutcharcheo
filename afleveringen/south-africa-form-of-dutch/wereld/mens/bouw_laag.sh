#!/bin/bash
# bouwt de leerlingen met vest of jas opnieuw
P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/mens
printf '%s\n' k2 k1 k3 k8 k7 k6 | OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 xargs -P 4 -n 1 $P klasmens.py > k4.log 2>&1
echo KLAAR >> k4.log
