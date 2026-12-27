#!/bin/bash
# bouwslot.sh SCRIPT naam ... : bouwt figuren in afv met een script (kopie van volkmens.py), hooguit twee tegelijk op deze machine
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/mens; Q=$1; shift; S=/tmp/claude-0/s/482401277063/scratchpad/kaap/keuring/slot
for i in $(seq 1 1800); do for s in 1 2; do exec 9>$S/bouw$s.lock; if flock -n 9; then MENSUIT=afv OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 1 /tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python $Q "$@"; exit; fi; done; sleep 1; done; echo "geen plek vrij"
