#!/bin/bash
# rij.sh : de hele film op ware grootte, scene na scene. slaat over wat er al is
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film
while pgrep -f "werk.py 2 hut2" > /dev/null; do sleep 2; done; sleep 2
python3 werk.py 2 "plein2 hd5 3332 6182" "keuken2 hd6 6162 8592" "moskee hd7 8592 10840" "paarl hd8 10840 13589" "staat hd9 13589 15886" "slot hd10 15886 18984"
