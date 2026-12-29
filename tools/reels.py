"""Prepara os vídeos do carrossel: junta os trechos escolhidos, tira o som e os dados do arquivo, põe em pé (9:16) e comprime.
uso: python tools/reels.py <pasta com v1.mp4...>   (para trocar um vídeo, mude o arquivo e os trechos abaixo)"""
import os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
P=sys.argv[1];M='public/media/'
# nome: arquivo, trechos em segundos, tamanho, instante da capa (no vídeo original)
R={'casa':('v2.mp4',[(0,2.8),(6,7.12),(7.22,8.14),(14.75,15.86),(16,16.85),(23.72,25.52),(29.02,32.6)],(540,960),1.2),
   'caneca':('v3.mp4',[(6.9,9.1),(9.2,11.85),(14.25,17.92),(20,21.92)],(540,960),15.6),
   'shake':('v4.mp4',[(0,2.92),(9.8,12.9),(21.6,24.5),(25.9,29.82)],(476,848),1.2),
   'brahma':('v1.mp4',[(0,9.25)],(440,784),8.9)}
def faz(n):
    f,ts,(w,h),c=R[n];sel='+'.join(f'between(t,{a},{b})' for a,b in ts);ent=['ffmpeg','-v','error','-y']
    v=f"fps=30,select='{sel}',setpts=N/30/TB,scale=-1:{h},crop={w}:{h}"
    subprocess.run(ent+['-i',f'{P}/{f}','-vf',v,'-an','-map_metadata','-1','-r','30','-c:v','libx264','-preset','slow','-profile:v','high','-crf','27','-maxrate','1100k','-bufsize','2200k','-pix_fmt','yuv420p','-movflags','+faststart',f'{M}reel-{n}.mp4'],check=True)
    t=f'{P}/_capa-{n}.png';subprocess.run(ent+['-ss',str(c),'-i',f'{P}/{f}','-frames:v','1','-vf',f'scale=-1:{h},crop={w}:{h}',t],check=True);Image.open(t).convert('RGB').save(f'{M}reel-{n}.webp',quality=74,method=6);os.remove(t)
    return f'{n}: {os.path.getsize(M+f"reel-{n}.mp4")//1024} KB, capa {os.path.getsize(M+f"reel-{n}.webp")//1024} KB'
with ThreadPoolExecutor(2) as e:print('\n'.join(e.map(faz,R)))
