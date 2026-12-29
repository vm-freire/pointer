"""Casquinha e milkshake girando, em pé (reel)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S;s=S.reset();from extras import *
D=os.path.join(OUT,'doces');os.makedirs(D,exist_ok=True)
P=[]
for f,x,z in ((cone,-.92,.55),(shake,.86,-.35)):
    e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
    for o in f():o.parent=e
    e.location=(x,0,z);P.append(e)
S.bggrad([(0,(.35,.12,.08)),(.5,(.8,.42,.34)),(1,(1,.78,.66))],.75);S.area((-3.5,-4,5),(0,0,.4),2.5,430,(1,.95,.88));S.area((4,-1.5,2.5),(0,0,.4),1.5,170,(1,.75,.6));S.area((1,4.5,3.5),(0,0,.5),2,380)
S.cam((0,-13,1.0),(0,0,.35),72);NF=60
for k in range(NF):
    w=TAU*k/NF
    for i,e in enumerate(P):e.rotation_euler=(.06*math.sin(w+i),.05*math.cos(w+i),w*(1 if i else -1));e.location.z=(.55,-.35)[i]+.07*math.sin(w+i*2)
    S.shot(os.path.join(D,'%03d.png'%k),540,960,24)
