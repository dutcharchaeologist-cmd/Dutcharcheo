#!/bin/bash
# reeks_test.sh breedte samples K shot... : testbeelden van een rij shots na elkaar
cd ../blender;W=$1;S=$2;K=$3;shift 3
for s in "$@";do p=opname.py;case $s in 6B|6N2|6O|6R2|7H|7J2) p=suropname.py;;esac;echo "== $s";./alleen.sh uit/t_$s.log $p $s $K $PWD/uit/t_${s}_$K.png $W $S;done
