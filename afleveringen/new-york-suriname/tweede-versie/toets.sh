#!/bin/bash
# toets.sh MODULE UIT "tijden in seconden" [breedte] : losse testbeelden met twee rekenaars; nooit meer dan een test tegelijk (geheugen)
export NODE_PATH=$(npm root -g);cd ../nieuw
exec 9>toets.slot;flock 9
A=$(python3 -I -c "
import sys;T=[round(float(x)*24) for x in sys.argv[1].split()];print(','.join(map(str,T[::2])),','.join(map(str,T[1::2])))" "$3")
P=();k=0;for l in $A;do timeout 280 nice -n 6 node render.js $1 $2 $l ${4:-640} "$5" > $2.t$k.log 2>&1 9>&- & P+=($!);k=$((k+1));done;wait "${P[@]}";grep -h -i "fout\|error\|MIST" $2.t*.log | sort | uniq -c | head -8;ls $2 | grep -c "jpg$"
