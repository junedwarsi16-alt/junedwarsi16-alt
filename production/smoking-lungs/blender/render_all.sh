#!/usr/bin/env bash
# Render Scenes 3-8 in order.  Usage:
#   ./render_all.sh            final quality on the GPU
#   ./render_all.sh --preview  quick half-resolution check
# Set BLENDER to your Blender executable if it is not on the PATH, e.g.
#   BLENDER=/Applications/Blender.app/Contents/MacOS/Blender ./render_all.sh
set -e
BLENDER="${BLENDER:-blender}"
cd "$(dirname "$0")"
EXTRA="$*"
for s in scene3_smoke_enters scene4_cilia scene5_mucus scene6_alveoli scene7_copd_cancer; do
  echo "=== $s ==="
  "$BLENDER" -b -P "$s.py" -- --render --gpu $EXTRA
done
for v in healthy damaged; do
  echo "=== scene8_final_warning ($v) ==="
  "$BLENDER" -b -P scene8_final_warning.py -- --variant "$v" --render --gpu $EXTRA
done
echo "Done. Videos are in ./renders"
