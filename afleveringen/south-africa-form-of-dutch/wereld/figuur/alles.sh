#!/bin/bash
# alle figuren opnieuw, vier tegelijk
cd "$(dirname "$0")"; P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python
printf '%s\n' "klas.py k2o 2.6" "klas.py k2 1.8" "tien.py m0 1.2" "tien.py m6 1.2" "klas.py leraar 1.5" "klas.py leraaro 1.3" "klas.py k1 1.3" "klas.py k3 1.3" "tien.py m1 1.2" "tien.py m2 1.2" "tien.py m3 1.2" "tien.py m4 1.2" "tien.py m5 1.2" "tien.py m7 1.2" "tien.py m8 1.2" "tien.py m9 1.2" "klas.py k1o 1.2" "klas.py k3o 1.2" "klas.py k4 1.2" "klas.py k4o 1.2" "klas.py k5 1.2" "klas.py k5o 1.2" "klas.py k6 1.2" "klas.py k6o 1.2" "klas.py k7 1.2" "klas.py k7o 1.2" "klas.py k8 1.2" "klas.py k8o 1.2" | xargs -P 4 -L 1 bash -c 'FIJN=$3 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$0" $1 $2 >> alles.log 2>&1' "$P"
echo KLAAR >> alles.log
