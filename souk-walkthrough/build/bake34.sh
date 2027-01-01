#!/bin/sh
# light bake of the 3rd and 4th floor: the storey, then its 22 apartments. About 1.5 hours on 4 cores
W=${SOUK_WORK:-/tmp/souk-work}; PY=${PY:-python}
for u in ${UNITS:-floor 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22}; do n=a34_$u; [ $u = floor ] && n=w34
  nice -n 5 $PY floor34.py $u $([ $u = floor ] && echo 4096 80) > $W/$n.log 2>&1 && nice -n 5 $PY pack.py $n >> $W/$n.log 2>&1; done
