#!/bin/sh
# thumbnails of the fully built floors: sh thumbs34.sh [unit ... | hall]   (without arguments: everything, three browsers at a time)
T=${TMPDIR:-/tmp}/souk-thumbs; export BARE=1 SIZE=480x300
jobs() { node -e '
const u = process.argv[1]; if (u === "hall") console.log(["liftw","court","north","stair","east","south","lifts","west"].map(r => `r_w34_${r}:3:hall:${r}`).join(" "));
else { const a = require("./layout34.json").units.find(x => x.n === +u); console.log([...a.rooms.map(r => r.id), ...(a.n === 6 ? [] : ["balcony"])].map(r => `r_a34_${u}_${r}:3:a${u}:${r}`).join(" ")); }' "$1"; }
[ $# = 0 ] && set -- hall $(seq 1 22)
i=0; for u in "$@"; do node shots.js "$T" $(jobs $u) & i=$((i+1)); [ $((i%3)) = 0 ] && wait; done; wait
cp "$T"/r_[aw]34_*.jpg ../img/
