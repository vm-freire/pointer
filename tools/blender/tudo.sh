# Vídeos e capas. As fotos e os modelos saem de refaz.sh; as imagens .webp, de web.py.
cd "$(dirname "$0")/../.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O=tools/blender/out; M=public/media
for v in chapa cheddar; do "$B" -b --factory-startup -P tools/blender/video.py -- $v 0 72 1 30 1 2>&1 | grep -E "Traceback|Error:|^Q (30|71) " & done; wait
X="-c:v libx264 -pix_fmt yuv420p -movflags +faststart -an -preset slow"
for v in chapa cheddar; do ffmpeg -y -loglevel error -framerate 24 -i $O/$v/%03d.png $X -crf 25 $M/$v.mp4; ffmpeg -y -loglevel error -framerate 24 -i $O/$v/%03d.png -vf "crop=506:900,scale=540:960" $X -crf 26 $M/$v-m.mp4; done
ffmpeg -y -loglevel error -framerate 24 -i $O/doces/%03d.png $X -crf 25 $M/doces.mp4
for i in $(seq 0 95); do printf "file 'chopp/%03d.png'\nduration 0.05\n" $((i<71?i:71)); done > $O/lista.txt
ffmpeg -y -loglevel error -f lavfi -i color=0x17120F:s=880x1100:r=20 -f concat -safe 0 -i $O/lista.txt -filter_complex "[0][1]overlay=shortest=1,crop=618:1100,scale=540:960" -r 20 $X -crf 25 $M/chopp.mp4
python tools/blender/web.py
