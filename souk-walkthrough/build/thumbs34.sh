#!/bin/sh
# thumbnails of the fully built floors: [FLOOR=34|67|5] sh thumbs34.sh [unit ... | hall]   (without arguments: everything, three browsers at a time)
T=${TMPDIR:-/tmp}/souk-thumbs; F=${FLOOR:-34}; export BARE=1 SIZE=480x300 F
jobs() { node -e '
const u = process.argv[1], F = process.env.F, fl = F[0]; if (u === "hall") console.log(["liftw","court","north","stair","east","south","lifts","west"].map(r => `r_w${F}_${r}:${fl}:hall:${r}`).join(" "));
else { const a = require(`./layout${F}.json`).units.find(x => x.n === +u), out = a.bal.length && a.bal[0].length < 6;      /* the round corner has windows only */
console.log([...a.rooms.map(r => r.id), ...(out ? ["balcony"] : [])].map(r => `r_a${F}_${u}_${r}:${fl}:a${u}:${r}`).join(" ")); }' "$1"; }
[ $# = 0 ] && set -- hall $(node -p "require('./layout$F.json').units.map(u => u.n).join(' ')")
i=0; for u in "$@"; do node shots.js "$T" $(jobs $u) & i=$((i+1)); [ $((i%3)) = 0 ] && wait; done; wait
cp "$T"/r_[aw]${F}_*.jpg ../img/
