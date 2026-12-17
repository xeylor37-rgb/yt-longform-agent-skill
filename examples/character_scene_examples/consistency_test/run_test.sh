#!/usr/bin/env sh
# Character consistency test with the real Lemo-Opuscar renderer (stills only, ~1 minute).
# Usage: sh run_test.sh [out_dir]      Needs the Lemo-Opuscar library at $LEMO (default ~/lemo-opuscar).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); RIG="$HERE/../../../character_system/rig"
LEMO=${LEMO:-$HOME/lemo-opuscar}; OUT=${1:-$HERE/out}
FILM=$(mktemp -d)/consistency_film               # Lemo-Opuscar refuses '..' paths, so assemble a self-contained film folder
mkdir -p "$FILM/rig" "$OUT"; cp "$HERE/index.html" "$FILM/"; cp "$RIG"/*.js "$FILM/rig/"
cd "$LEMO"
node core/render/still.mjs "$FILM" 1 5 9 14 19 --out "$OUT"
PY=.venv/Scripts/python.exe; [ -x "$PY" ] || PY=.venv/bin/python
ls "$OUT"/*.png >/dev/null 2>&1 && EXT=png || EXT=jpg
"$PY" core/render/sheet.py "$OUT/contact_sheet.jpg" "$OUT"/*."$EXT" --cols 2 || true
echo "stills in $OUT — inspect: same face construction, no headphones on Narrator, feet on floor, shadows match the sun, pillar occludes."
