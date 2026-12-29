import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S;which=sys.argv[-1];s=S.reset();from extras import *
t=time.time()
if which=='doces':
    for o in cone():o.location.x-=1.15;o.location.z+=.15
    for o in shake():o.location.x+=1.0
    S.bg((.95,.62,.5),.7);S.area((-3.5,-4,5),(0,0,.4),2.5,420,(1,.95,.88));S.area((4,-1.5,2.5),(0,0,.4),1.5,160,(1,.75,.6));S.area((1,4.5,3.5),(0,0,.5),2,380);S.cam((0,-10,1.2),(0,0,.1),72)
else:
    moto();S.bg((.95,.45,.12),.5);S.area((-3,-4,6),(0,0,1.2),3,620);S.area((5,-2,3),(0,0,1),2,320,(1,.8,.6));S.area((0,5,5),(0,0,1),2,400);S.cam((5.5,-7.5,5),(0,0,1.35),70)
S.shot(os.path.join(OUT,'teste_%s.png'%which),820,700,40);print('DONE',time.time()-t)
