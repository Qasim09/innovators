#!/bin/sh
# thumbnails of the fully built floors: [FLOOR=34|67|5|8|g|m|1|2|lg|b1|b2|r] sh thumbs34.sh [unit ... | hall]   (without arguments: everything, three browsers at a time)
T=${TMPDIR:-/tmp}/souk-thumbs; F=${FLOOR:-34}; export BARE=1 SIZE=480x300 F
jobs() { node -e '
const u = process.argv[1], F = process.env.F, fl = F.length > 1 && /^\d/.test(F) ? F[0] : F.toUpperCase(), raw = u === "hall" && require("zlib").gunzipSync(Buffer.from(require("fs").readFileSync(`../data/w${F}.js`, "utf8").match(/="([^"]+)"/)[1], "base64")), stops = raw && JSON.parse(raw.subarray(4, 4 + raw.readUInt32LE(0))).meta.rooms.map(r => r.id); if (raw) console.log(stops.map(r => `r_w${F}_${r}:${fl}:hall:${r}`).join(" "));
else { const b = require("zlib").gunzipSync(Buffer.from(require("fs").readFileSync(`../data/a${F}_${u}.js`, "utf8").match(/="([^"]+)"/)[1], "base64"));
console.log(JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0))).meta.rooms.map(r => r.id).map(r => `r_a${F}_${u}_${r}:${fl}:a${u}:${r}`).join(" ")); }' "$1"; }
[ $# = 0 ] && set -- hall $([ -f ../data/a${F}_1.js ] && node -p "require('./layout$F.json').units.map(u => u.n).join(' ')")
i=0; for u in "$@"; do node shots.js "$T" $(jobs $u) & i=$((i+1)); [ $((i%3)) = 0 ] && wait; done; wait
cp "$T"/r_[aw]${F}_*.jpg ../img/
