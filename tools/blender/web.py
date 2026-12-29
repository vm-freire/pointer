"""Converte os renders em .webp para o site."""
import glob,os
from PIL import Image
O='tools/blender/out/';M='public/media/'
def existe(p):return os.path.exists(O+p)
for p in glob.glob(O+'lanche-*.png'):Image.open(p).save(M+os.path.basename(p)[:-4]+'.webp',quality=84,method=6)
for p in glob.glob(O+'cena-*.png'):Image.open(p).convert('RGB').save(M+os.path.basename(p)[:-4]+'.webp',quality=80,method=6)
for p in glob.glob(O+'ing-*.png'):
    i=Image.open(p);i.crop(i.getchannel('A').point(lambda v:255*(v>8)).getbbox()).save(M+os.path.basename(p)[:-4]+'.webp',quality=82,method=6)
for v,f in (('chapa','010'),('cheddar','010'),('doces','008')):
    if existe(f'{v}/{f}.png'):Image.open(O+f'{v}/{f}.png').convert('RGB').save(M+v+'.webp',quality=74,method=6)
Image.open(O+'chapa/045.png').convert('RGB').crop((280,0,1405,900)).resize((1000,800),Image.LANCZOS).save(M+'cena-chapa.webp',quality=80,method=6)
b=Image.new('RGB',(880,1100),(0x17,0x12,0x0F));k=Image.open(O+'chopp/060.png').convert('RGBA');b.paste(k,(0,0),k);b.crop((131,0,749,1100)).resize((540,960),Image.LANCZOS).save(M+'chopp.webp',quality=76,method=6)
