#!/bin/bash
# voorbeeld.sh MODULE UIT A B BREEDTE EXTRA : alle beelden van A tot B met vier rekenaars tegelijk
export NODE_PATH=$(npm root -g);cd ../nieuw
P=();for k in 0 1 2 3;do node render.js $1 $2 $k/4/$3/$4/${7:-1} $5 "$6" > $2.$k.log 2>&1 & P+=($!);done;wait "${P[@]}";echo "klaar $2 $(ls $2 | grep -c 'jpg$')"
