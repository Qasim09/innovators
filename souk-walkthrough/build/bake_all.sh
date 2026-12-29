#!/bin/sh
# full light bake, about 25 minutes on 4 cores; PY is a Python 3.13 with bpy, numpy, scipy, pillow
W=${SOUK_WORK:-/tmp/souk-work}; PY=${PY:-python}
for u in ${UNITS:-bed2 bed1 studio}; do nice -n 5 $PY apartment.py $u 2048 ${SPP:-72} > $W/$u.log 2>&1 && $PY pack.py $u >> $W/$u.log 2>&1; done
nice -n 5 $PY tower.py 3072 ${TSPP:-24} > $W/tower.log 2>&1 && $PY pack.py tower >> $W/tower.log 2>&1
