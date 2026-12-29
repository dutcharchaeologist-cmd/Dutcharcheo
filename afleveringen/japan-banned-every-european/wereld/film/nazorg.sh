# zodra de eerste ronde klaar is: de vier opnieuw te maken delen alsnog rekenen
cd /tmp/claude-0/s/482401277063/scratchpad/japan/werk/wereld/film
for ronde in 1 2 3; do while pgrep -x -f "bash film_hd.sh" > /dev/null; do sleep 60; done; grep -q HDKLAAR film_hd.log && break; sleep 5; bash hervat_hd.sh; sleep 30; done
