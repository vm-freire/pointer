import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S;s=S.reset();from food import *
t=time.time()
def at(o,z,rz=0):
    for q in (o if isinstance(o,tuple) else (o,)):q.location.z=z;q.rotation_euler.z=rz
at(bun_bottom(),0);z=.26
at(sauce('maionese','#FBF0D8',3),z);z+=.05
at(patty(),z);z+=.26
at(cheese('cheddar','#F59A17',1),z+.02,.78);z+=.06
at(bacon(),z,.25);z+=.1
at(lettuce(),z);z+=.1
at(tomato(),z);z+=.16
at(onion(),z);z+=.11
at(pickles(),z);z+=.07
at(sauce('maio2','#FBF0D8',9),z);z+=.05
at(bun_top(),z)
S.bg((.9,.42,.1),.55);S.area((-3.5,-4,5),(0,0,.8),2.5,420,(1,.9,.78));S.area((4,-1.5,2.5),(0,0,.8),1.5,190,(1,.72,.45));S.area((1,4.5,3.5),(0,0,1),2,420,(1,.85,.6))
S.cam((0,-7.2,2.1),(0,0,.92),78);print('MODEL',time.time()-t);S.shot(os.path.join(OUT,'teste1.png'),820,760,40);print('DONE',time.time()-t)
