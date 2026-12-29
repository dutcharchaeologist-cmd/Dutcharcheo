#!/bin/bash
# reeks.sh "module map van tot" "module map van tot" ... : reken stukken na elkaar in Full HD, op de achtergrond
cd "$(dirname "$0")"; for r in "$@"; do set -- $r; ./reken.sh $1 $2 $3 $4; done; echo "REEKS KLAAR $(date +%T)" >> reeks.log
