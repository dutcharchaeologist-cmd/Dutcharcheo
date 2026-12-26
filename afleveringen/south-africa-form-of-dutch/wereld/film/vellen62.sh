#!/bin/bash
# vellen62.sh : alle personages van voren en van opzij, vier per vel -> keur/NN.jpg
cd "$(dirname "$0")"; mkdir -p keur
maak(){ i=$1; shift; [ -s ps/k$i-v/00000.jpg ] && [ -z "$NIEUW" ] || ./poster2.sh k$i-v 14 "$@" >/dev/null 2>&1; DR=1.15 ./poster2.sh k$i-z 6 "$@" >/dev/null 2>&1; /tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python - $i "$@" <<'E2'
import sys
from PIL import Image,ImageDraw,ImageFont
i=sys.argv[1];N=sys.argv[2:];D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';s=Image.new('RGB',(1920,1960),(20,20,22))
for j,k in enumerate('vz'):
    p=D+f'ps/k{i}-{k}/00000.jpg'
    try:s.paste(Image.open(p).crop((0,60,1920,1010)),(0,40+j*960))
    except Exception as e:print('geen beeld',p,e)
ImageDraw.Draw(s).text((20,6),f'vel {i}: '+'  |  '.join(N)+'   (boven: van voren, links naar rechts; onder: van opzij)',font=ImageFont.truetype(D+'tex/LibreCaslonText_wght.ttf',24),fill=(235,225,205));s.save(D+f'keur/{i}.jpg',quality=90)
E2
}
L=("riebeeck heer1 heer2 klerk" "meester58 krotoa1 krotoa1o krotoa2" "krotoa3 herder1s herder2 herderin" "herderkind kh85 ank1 ank2" "ank3 ank4 ank5 ank6" "leer1 leer2 leer3 reede" "secr boer85 kd1 kd2" "lo1 lo2 lo3 lo4" "lo5 oud25 oud25b jong25" "jong25w afslag bied1 bied2" "bied3 bied4 bied5 teenstra" "kok25 kind25 kind25b trek1" "trek2 trek3 dien1 dien2" "dien3 dien4 guru gurus" "effendi effendiz ml1 ml2" "ml3 herder1 oud25 riebeeck")
for ((k=0;k<${#L[@]};k+=2)); do maak $(printf %02d $k) ${L[$k]} & [ $((k+1)) -lt ${#L[@]} ] && maak $(printf %02d $((k+1))) ${L[$((k+1))]} & wait; done
