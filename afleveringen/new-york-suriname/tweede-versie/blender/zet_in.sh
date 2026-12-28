#!/bin/bash
# zet_in.sh SHOT clip.mp4 [begin_s] [snelheid] : zet een bewegend shot in de film: beelden maken, oude versie van het shot weghalen, shot vrijgeven om in te pakken
set -e;B=../blender;N=../nieuw;S=$1
R=$(python3 -I -c "
import json,sys
for r in json.load(open('$N/shotlijst.json')):
    if '%d%s'%(r['m'],r['id'])==sys.argv[1]:print(r['m'],r['id'],round(r['t0']*24),round(r['t1']*24))" $S);set -- $R "$2" "${3:-0}" "${4:-pas}";M=$1;I=$2;A=$3;E=$4
# eerst uit de wachtrij, dan pas de oude versie weg en de nieuwe beelden erin
python3 -I -c "
p='$N/vrij.txt';v=open(p).read().split();open(p,'w').write(' '.join(x for x in v if x!='$S')+'\n')"
sleep 1;OUD=$N/seg/$(printf %05d $A)_p${M}_$I.mp4;mkdir -p $N/seg_oud;[ -f $OUD ] && mv $OUD $N/seg_oud/
${PY:-python3} $B/clip_in.py $S "$5" "$6" "$7"
n=0;for f in $(seq $A $((E-1)));do [ -s $N/hdf/$(printf %05d $f).jpg ] && n=$((n+1));done
if [ $n -eq $((E-A)) ];then cp $N/p$M.js $N/hdbron/ 2>/dev/null || true;echo -n " $S" >> $N/vrij.txt;echo "$S in de film gezet: $n beelden";else echo "FOUT $S: $n van $((E-A)) beelden";fi
