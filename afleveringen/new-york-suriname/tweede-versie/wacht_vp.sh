#!/bin/bash
# na de proefversie: de gewijzigde shot in scène 8 opnieuw, dan film en vellen voor de keuring
cd ../nieuw
until grep -q "^p12 " /tmp/claude-0/-home-user-Dutcharcheo/b2300da6-395c-515e-9ab1-1469cbc03f38/tasks/bs5xhzffb.output;do sleep 5;done
for n in $(seq 10896 4 11076);do rm -f vp/$(printf %05d $n).jpg;done
./voorbeeld.sh p8 vp 10896 11080 640 "" 4
${PY:-python3} keurbeeld.py film vel
echo klaar
