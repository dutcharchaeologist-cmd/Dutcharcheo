#!/bin/bash
# vel8.sh "../mensv/a,../mensv/b" AZ H D ST : acht fasen van een pas op een vel
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); rm -rf mv1; timeout 150 node render.js kijkmens mv1 0,4,8,12,16,20,24,28 960 "L=$1&h=${3:-.48}&d=${4:-2.1}&az=${2:-62}&st=${5:-.62}&fov=30&ap=1&tempo=.75" 2>&1 | grep "FOUT\|rror" | grep -v 404 | cut -c1-400
/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python - <<'E2'
from PIL import Image
import glob
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';F=sorted(glob.glob(D+'mv1/*.jpg'));s=Image.new('RGB',(2000,1080))
for i,f in enumerate(F[:8]):
    im=Image.open(f);w,h=im.size;s.paste(im.crop((int(w*.24),0,int(w*.76),h)).resize((500,540),Image.LANCZOS),((i%4)*500,(i//4)*540))
s.save(D+'volkvel.jpg',quality=90)
E2
