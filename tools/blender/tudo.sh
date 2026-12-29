cd "$(dirname "$0")/../.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O=tools/blender/out; M=public/media
"$B" -b --factory-startup -P tools/blender/video.py -- chapa 0 72 1 30 1 2>&1 | grep -E "Error|^Q (30|71) " | grep -v CUEW & "$B" -b --factory-startup -P tools/blender/video.py -- cheddar 0 72 1 30 1 2>&1 | grep -E "Error|^Q (30|71) " | grep -v CUEW & wait
"$B" -b --factory-startup -P tools/blender/giro.py 2>&1 | grep -E "Error|Traceback" | grep -v CUEW
X="-c:v libx264 -pix_fmt yuv420p -movflags +faststart -an -preset slow"
for v in chapa cheddar; do ffmpeg -y -loglevel error -framerate 24 -i $O/$v/%03d.png $X -crf 25 $M/$v.mp4; ffmpeg -y -loglevel error -framerate 24 -i $O/$v/%03d.png -vf "crop=506:900,scale=540:960" $X -crf 26 $M/$v-m.mp4; ffmpeg -y -loglevel error -i $O/$v/010.png -q:v 74 $M/$v.webp; done
ffmpeg -y -loglevel error -framerate 24 -i $O/doces/%03d.png $X -crf 25 $M/doces.mp4; ffmpeg -y -loglevel error -i $O/doces/008.png -q:v 74 $M/doces.webp
ffmpeg -y -loglevel error -f lavfi -i color=0x17120F:s=880x1100:r=20 -framerate 20 -i $O/chopp/%03d.png -filter_complex "[0][1]overlay=shortest=1,crop=618:1100,scale=540:960,tpad=stop_mode=clone:stop_duration=1.2" $X -crf 25 $M/chopp.mp4; ffmpeg -y -loglevel error -f lavfi -i color=0x17120F:s=880x1100 -i $O/chopp/060.png -filter_complex "[0][1]overlay,crop=618:1100,scale=540:960" -frames:v 1 -q:v 74 $M/chopp.webp
ls -la $M/*.mp4 | awk '{print $5}' | tr '\n' ' '; echo FIM
