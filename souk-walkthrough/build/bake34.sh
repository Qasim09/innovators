#!/bin/sh
# light bake of one sheet's floors: the storey, then its apartments. FLOOR=34 (default), 67 or 5; about 2 hours each on 4 cores
W=${SOUK_WORK:-/tmp/souk-work}; PY=${PY:-python}; F=${FLOOR:-34}
for u in ${UNITS:-floor $($PY -c "import json; print(*[u['n'] for u in json.load(open('layout$F.json'))['units']])")}; do n=a${F}_$u; [ $u = floor ] && n=w$F
  nice -n 5 $PY floor34.py $u $([ $u = floor ] && echo 4096 ${SPP:-32}) --fl=$F > $W/$n.log 2>&1 && nice -n 5 $PY pack.py $n >> $W/$n.log 2>&1; done
