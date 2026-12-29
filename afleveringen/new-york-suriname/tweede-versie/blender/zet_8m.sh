#!/bin/bash
# zet_8m.sh : maakt van de sleutelbeelden van het kanonshot (8M) een vloeiend shot en zet het in de film
set -e;B=../blender;N=../nieuw;PY=${PY:-python3};cd $B
[ $(ls k8m | grep -c png) -eq 23 ] || { echo "nog geen 23 sleutelbeelden";exit 1; }
for k in 0 1 2;do AF=kanon_af $PY tussen.py k8m k8m_af $k/3 > uit/tussen_$k.log 2>&1 & done;wait
python3 -I -c "
p='$N/vrij.txt';v=open(p).read().split();open(p,'w').write(' '.join(x for x in v if x!='8M')+'\n')"
sleep 1;O=$N/seg/11892_p8_M.mp4;[ -f $O ] && mv $O $N/seg_oud/11892_p8_M_wielen.mp4
n=0;for f in $(seq 11892 12022);do s=k8m_af/$(printf %05d $f).jpg;[ -s $s ] && cp $s $N/hdf/ && n=$((n+1));done
echo "8M: $n van 131 beelden klaargezet";[ $n -eq 131 ] && echo -n " 8M" >> $N/vrij.txt
