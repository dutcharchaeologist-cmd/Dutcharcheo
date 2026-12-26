#!/bin/bash
# poster.sh : alle personages per scene op een vel
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); rm -rf ps; mkdir -p ps
r() { L=$(for n in $2; do printf '../mensv/%s,' $n; done | sed 's/,$//'); timeout 170 node render.js kijkmens ps/$1 0 1920 "L=$L&h=.455&d=$3&az=6&st=$4&fov=30&ap=1" > ps/$1.log 2>&1; }
r a "riebeeck heer1 heer2 klerk meester58 krotoa1 krotoa2" 3.0 .43 & r b "herder1 herder2 herderin herderkind krotoa3 kh85" 3.0 .50 & wait
r c "ank1 ank2 ank3 ank4 ank5 ank6 leer1 leer2 leer3" 3.0 .34 & r d "reede secr boer85 kd1 kd2 lo1 lo2 lo3 lo4 lo5" 3.0 .31 & wait
r e "afslag bied1 bied2 bied3 bied4 bied5 teenstra" 3.0 .43 & r f "kok25 oud25 jong25 kind25 kind25b dien1 dien2 dien3 dien4" 3.0 .34 & wait
r g "trek1 trek2 trek3 guru gurus effendi" 3.0 .50 & r h "effendiz ml1 ml2 ml3" 3.0 .62 & wait
