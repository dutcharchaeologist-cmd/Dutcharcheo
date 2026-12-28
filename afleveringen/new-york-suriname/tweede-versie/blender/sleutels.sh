#!/bin/bash
# sleutels.sh samples shot[:a|:b|:ab] ... : begin- en eindbeeld op volle grootte (1920x1080) in clip/
cd ../blender;S=$1;shift
for x in "$@";do s=${x%%:*};w=ab;[[ $x == *:* ]] && w=${x##*:};p=opname.py;case $s in 6B|6N2|6O|6R2|7J2) p=suropname.py;;esac
 for k in a b;do [[ $w == *$k* ]] || continue;K=0;[ $k = b ] && K=1;echo "== $s $k";./alleen.sh uit/s_${s}_$k.log $p $s $K $PWD/clip/${s}_$k.png 1920 $S;done;done
