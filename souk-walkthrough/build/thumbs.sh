#!/bin/sh
# room thumbnails used in the panel and the room strip
T=${TMPDIR:-/tmp}/souk-thumbs; export BARE=1 SIZE=480x300
for u in bed2:4 bed1:6 studio:7; do h=${u%:*}; f=${u#*:}; r="living kitchen bed1 bed2 bath1 bath2 balcony"; [ $h = bed1 ] && r="living kitchen bed1 bath1 balcony"; [ $h = studio ] && r="living kitchen bath1 balcony"
  j=""; for x in $r; do j="$j r_${h}_$x:$f:$h:$x"; done; node shots.js "$T" $j & done; wait
cp "$T"/r_*.jpg ../img/
