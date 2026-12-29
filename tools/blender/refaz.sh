# Modelos, fotos e o giro dos doces, em duas filas.
cd "$(dirname "$0")/../.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O=tools/blender/out
r(){ "$B" -b --factory-startup -P tools/blender/$1.py -- $2 2>&1 | grep -E "Traceback|Error:|^GLB|^OK" ; }
( r export comida; r export doces
for w in comida doces; do npx gltf-transform optimize $O/$w.glb public/models/$w.glb --compress meshopt --texture-compress webp --texture-size 1024 --simplify true --simplify-error 0.0007 --simplify-ratio 0.35 --join false --flatten false --palette false --instance false 2>&1 | tail -1; done; echo MODELOS_PRONTOS; r giro x; echo GIRO_PRONTO ) &
( r fotos lanches; r fotos ing; r fotos cenas; echo FOTOS_PRONTAS ) &
wait; echo FIM
# versão leve do lanche para celular
npx gltf-transform optimize tools/blender/out/comida.glb public/models/comida-m.glb --compress meshopt --texture-compress webp --texture-size 512 --simplify true --simplify-error 0.0018 --simplify-ratio 0.12 --join false --flatten false --palette false --instance false
