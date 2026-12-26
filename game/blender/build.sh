#!/bin/sh
# Rebuilds every model and texture. Needs: pip install bpy==5.2.6 pillow, and npx for packing.
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); mkdir -p ../assets
for s in jacht snauw spiegel; do python ship_models.py $s "$T/$s.glb"; done
python gear.py "$T/gear.glb"; python land.py "$T/land.glb"; python amsterdam.py city "$T/city.glb"; python amsterdam.py town "$T/town.glb"; python fort.py "$T/fort.glb"; python flora.py "$T/flora.glb"; python animals.py "$T/animals.glb"; python textures.py ../assets/tex; python textures.py ../assets/tex/hd 1024; python orm.py ../assets/tex/hd; node erosion.mjs "$T/e.rgb"; python -c "import sys; from PIL import Image; Image.frombytes('RGB', (960, 576), open(sys.argv[1], 'rb').read()).save('../assets/tex/erosion.webp', quality=95, method=6)" "$T/e.rgb"; python nature.py ../assets/tex
python photo.py photo ../assets/tex  # photo-like materials, carved work and sailcloth go over the drawn ones
for m in jacht snauw spiegel gear land city town fort flora animals; do npx -y @gltf-transform/cli@4 quantize "$T/$m.glb" "../assets/$m.glb" --quantize-position 14 --quantize-normal 8 --quantize-color 8; done
# People: MPFB must point to the MakeHuman data (see body.py). About a minute and a half each.
mkdir -p ../assets/folk ../assets/tex/folk ../assets/tex/hd/folk; python people.py strand "$T/p"
for n in sailor1 sailor2 captain guide scholar wright woman1 woman2; do python people.py $n "$T/p"; npx -y @gltf-transform/cli@4 quantize "$T/p/$n.glb" "../assets/folk/$n.glb" --quantize-position 14 --quantize-normal 8 --quantize-color 8 --quantize-texcoord 12; done
python - "$T/p" <<'PY'
import sys, glob, os; from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.webp'):
    n = os.path.basename(f); i = Image.open(f); i.save('../assets/tex/hd/folk/' + n, quality=88, exact=True)
    if not n.endswith('_n.webp'): i.resize((i.width // 2, i.height // 2), Image.LANCZOS).save('../assets/tex/folk/' + n, quality=86, exact=True)
PY

# Photo-like skin and clothes: look at every person from all sides and put the pictures in photo/folk back on. Needs: pip install opencv-python-headless scipy
for n in sailor1 sailor2 captain guide scholar wright woman1 woman2; do python folk_views.py $n "$T/v"; python folk_photo.py $n "$T/v" photo/folk ../assets/tex; done
# What the photographs and the cloth simulation left wrong: hands painted on clothes, dark palms, belts and aprons that hang on the arms. The shipwright and the guide go first, others borrow skin and linen from them.
for n in wright guide sailor1 sailor2 captain scholar woman1 woman2; do python folk_mend.py $n ../assets; done
