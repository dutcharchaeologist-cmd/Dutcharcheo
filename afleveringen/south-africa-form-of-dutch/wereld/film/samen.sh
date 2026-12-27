#!/bin/bash
# samen.sh : zet de delen van elke scene achter elkaar en controleert de taal
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film
cat moskee_a.js moskee_b.js moskee_c.js moskee_d.js moskee_za.js > moskee.js; cat paarl_a.js paarl_b.js paarl_c.js paarl_z.js > paarl.js; cat staat_a.js staat_b.js staat_z.js > staat.js; cat slot_a.js slot_b.js slot_c.js slot_z.js > slot.js
for m in kern dingen hal land water doorkijk figlaad_echt menslaad3 hut2 fortland2 kamer2 plein2 keuken2 moskee paarl staat slot; do node --check --input-type=module < $m.js 2>/tmp/claude-0/s/482401277063/scratchpad/fout.txt || { echo "FOUT in $m"; head -6 /tmp/claude-0/s/482401277063/scratchpad/fout.txt; }; done; echo samen klaar
