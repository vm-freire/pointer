"""Prova rápida: dois lanches e os doces de perto. uso: -- lanche|doces"""
import sys,os,runpy;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);w=sys.argv[-1]
sys.argv[-1]='nada';g=runpy.run_path(os.path.join(D,'fotos.py'));S,OUT,lanche,luzes=g['S'],g['OUT'],g['lanche'],g['luzes'];import bpy
luzes()
if w=='lanche':
    for x,i in ((-1.6,'saladbacon'),(1.6,'bacon')):lanche(i,(x,0,0))
    S.cam((0,-9,2.2),(0,0,.9),62);S.shot(os.path.join(OUT,'prova-lanche.png'),1300,640,24)
else:
    for x,f,z in ((-1.0,g['cone'],1.2),(1.0,g['shake'],.0)):
        for o in f():o.location.x+=x;o.location.z+=z
    S.cam((0,-9,2.9),(0,0,1.0),62);S.shot(os.path.join(OUT,'prova-doces.png'),1100,900,24)
