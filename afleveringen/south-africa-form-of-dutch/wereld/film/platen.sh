#!/bin/bash
# platen voor de doorgangen: beelden van de volgende scene die door een deur of lijst al te zien zijn
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film; export NODE_PATH=$(npm root -g)
(node render.js slot pls 0/2/15716/15803 1920 deel=a; node render.js slot pls 0/2/15803/15889 1920 deel=a) > pls1.log 2>&1 &
(node render.js slot pls 1/2/15716/15803 1920 deel=a; node render.js slot pls 1/2/15803/15889 1920 deel=a; node render.js paarl plm 0/1/10745/10843 1920 deel=ab) > pls2.log 2>&1 & wait
