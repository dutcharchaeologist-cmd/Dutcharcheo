#!/bin/bash
# alleen.sh LOG programma argumenten... : zet de andere rekenaars (van mijzelf) stil, laat Blender alleen rekenen, en laat ze daarna weer doorgaan
L=$1;shift;exec 8>../blender/alleen.slot;flock 8
stil(){ ps -eo pid,args | grep "chromium_headless_shell-1243\|pak_vrij.py\|maak.py hdf" | grep -v "grep\|alleen.sh" | awk '{print $1}'; }
door(){ for p in $(stil);do kill -CONT $p 2>/dev/null;done; };trap door EXIT INT TERM
for p in $(stil);do kill -STOP $p 2>/dev/null;done
cd ../blender;s=$(date +%s);${PY:-python3} "$@" > $L 2>&1 8>&-;echo "code $? na $(($(date +%s)-s)) s" >> $L;grep -a "geheugen\|BEELD\|Error\|line [0-9]\|TIJD\|huizen \|^code" $L | cut -c1-300
