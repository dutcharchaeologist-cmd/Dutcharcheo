#!/bin/bash
cd "$(dirname "$0")"; for q in "$@"; do set -- ${q/:/ }; nice -n 6 python3 lapauto.py $1 $2; done; date +%T
