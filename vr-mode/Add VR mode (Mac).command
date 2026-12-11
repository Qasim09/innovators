#!/bin/bash
# Seventeen Villas tour: adds VR mode (headsets and phone VR boxes).
# Put this file and vr.js in the tour folder (the one with index.html), then double-click it.
# It keeps a copy of your page as "index (before VR).html" and changes nothing else.

cd "$(dirname "$0")" || exit 1
echo ""
echo "  Seventeen Villas tour · add VR mode"
echo "  -----------------------------------"

finish() { echo ""; read -n 1 -s -r -p "  Press any key to close this window."; echo ""; exit "$1"; }
fail() { echo ""; echo "  ✗ $1"; finish 1; }

[ -f index.html ] || fail "index.html is not in this folder. Put this file and vr.js in your tour folder (the one with index.html, panos and media), then open this file again."
[ -f vr.js ] || fail "vr.js is not in this folder. Copy vr.js into your tour folder too, then open this file again."
command -v perl >/dev/null 2>&1 || fail "This Mac can't make the change automatically. Follow the steps in 'HOW TO ADD VR MODE.txt' instead."

if grep -q 'src="vr.js"' index.html; then
  echo ""
  echo "  ✓ VR mode is already in this tour. Nothing was changed."
  finish 0
fi

cp -p index.html "index (before VR).html" || fail "Could not save a backup copy of index.html. Nothing was changed."

export SV_HOOK='/* ---------- VR mode: lets vr.js use the tour'"'"'s scenes and photos ---------- */
try { window.SVTOUR = {S, byId, fetchPano, go:(id,y,p)=>go(id,y,p), cur:()=>cur, viewer:()=>viewer,
  PROJ: typeof PROJ!=="undefined"?PROJ:{}, GROUPS: typeof GROUPS!=="undefined"?GROUPS:{}, NARR: typeof NARR!=="undefined"?NARR:null, UR: typeof UR!=="undefined"?UR:null,
  tr: typeof tr==="function"?tr:(s=>s), track: typeof track==="function"?track:null, toast: typeof toast==="function"?toast:null,
  lang:()=>typeof LANG!=="undefined"?LANG:"en", voiceOn:()=>typeof voiceOn!=="undefined"&&!!voiceOn, playing:()=>typeof playT!=="undefined"&&!!playT,
  stopPlay:()=>{ if (typeof stopPlay==="function") stopPlay(); }, rotOn:()=>typeof rotOn==="undefined"||!!rotOn}; } catch(e) { console.warn("VR mode hook", e); }'

perl -0777 -i -pe 's{\}(\s*)</script>(\s*)</body>}{$ENV{SV_HOOK}\n\}\n</script>\n<script src="vr.js"></script>\n</body>}' index.html

if grep -q 'window.SVTOUR' index.html && grep -q 'src="vr.js"' index.html; then
  echo ""
  echo "  ✓ VR mode added."
  echo ""
  echo "    · Your old page is saved as \"index (before VR).html\"."
  echo "    · Start the tour as usual. Look for the VR button (goggles icon, top right)"
  echo "      or \"View in VR headset / VR box\" on the start screen."
  echo "    · Headsets and phones only allow VR when the tour is opened from a"
  echo "      secure web address (https://), for example from your website."
  finish 0
else
  cp -p "index (before VR).html" index.html
  fail "This index.html looks different from the one VR mode expects, so nothing was changed. Follow the steps in 'HOW TO ADD VR MODE.txt' instead, or ask Claude to add it."
fi
