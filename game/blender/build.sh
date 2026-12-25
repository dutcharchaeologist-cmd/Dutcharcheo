#!/bin/sh
# Rebuilds every model and texture. Needs: pip install bpy==5.2.6 pillow, and npx for packing.
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); mkdir -p ../assets
for s in jacht snauw spiegel; do python ship_models.py $s "$T/$s.glb"; done
python gear.py "$T/gear.glb"; python land.py "$T/land.glb"; python flora.py "$T/flora.glb"; python textures.py ../assets/tex; python textures.py ../assets/tex/hd 1024; python nature.py ../assets/tex
for m in jacht snauw spiegel gear land flora; do npx -y @gltf-transform/cli@4 quantize "$T/$m.glb" "../assets/$m.glb" --quantize-position 14 --quantize-normal 8 --quantize-color 8; done
