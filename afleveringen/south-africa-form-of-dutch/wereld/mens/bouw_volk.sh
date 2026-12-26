#!/bin/bash
# bouw_volk.sh AANTAL naam naam ... : personages een voor een, rustig op de achtergrond
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/mens; N=$1; shift
printf '%s\n' "$@" | MENSUIT=afv OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 19 xargs -P $N -n 1 /tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python volkmens.py >> volk.log 2>&1; echo "KLAAR $*" >> volk.log
