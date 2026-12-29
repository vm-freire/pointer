"""Sequência do chopp: caneca gelada enchendo na chopeira. uso: -- <ini> <fim> <passo> <amostras> <escala>"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S;s=S.reset();from extras import *
ini,fim,passo,spp,esc=int(sys.argv[-5]),int(sys.argv[-4]),int(sys.argv[-3]),int(sys.argv[-2]),float(sys.argv[-1])
NF=72;D=os.path.join(OUT,'chopp');os.makedirs(D,exist_ok=True);e01=lambda a,b,x:smooth(a,b,x)
H,Ri,Ro=1.62,.60,.70
m=N('gelo');n1=m.noise(3.2,6,.65);n2=m.noise(26,5,.7)
rg=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.7),m.math('MULTIPLY',n2,.35)),[(.42,(.03,)*3),(.66,(.42,)*3)])
vid=m.set(color=(.97,.985,1),rough=rg,trans=1,ior=1.45,normal=m.bump(n2,.12,.01))
mug=[]
def f(x,y,z,r,a,h):
    if r>Ri+.02 and h>.5:
        k=smooth(.12,.3,z)*smooth(H-.12,H-.34,z);q=1-.055*k*(.5+.5*math.cos(a*10))
        return (x*q,y*q,z)
    return (x,y,z)
pr=[(0,0,1),(.55,0,1),(.66,.03,1),(Ro,.1,1),(Ro+.01,.5,1),(Ro+.01,1.1,1),(Ro-.01,1.45,1),(Ro-.03,H-.02,1),(Ro-.055,H,1),(Ri+.01,H-.02,.4),(Ri,1.4,.4),(Ri,.6,.4),(Ri,.24,.4),(Ri-.08,.16,.4),(0,.15,.4)]
mug.append(disc('caneca',resample(pr,110)[::-1],200,f,vid))
hp=catmull([(.66,1.36,0),(.92,1.40,0),(1.13,1.22,0),(1.14,.8,0),(1.02,.44,0),(.66,.30,0)],9);mug.append(sweep('alca',[(x,0,z) for x,z,_ in hp],lambda t:.085+.02*abs(2*t-1)**3,20,lambda b,t:1+.18*abs(math.cos(b)),None,vid))
# gotas
ag=N('agua').set(color=(1,1,1),rough=.0,trans=1,ior=1.33);rng=random.Random(4);V=[];F=[];ds=[]
def gota(V,F,a,z,sz,al=1):
    b0=len(V);ca,sa=math.cos(a),math.sin(a);R=Ro+.004;rs,sg=5,10
    for i in range(rs+1):
        t=i/rs*math.pi/2
        for j in range(sg):
            b=TAU*j/sg;u=math.sin(t)*math.cos(b)*sz;w=math.sin(t)*math.sin(b)*sz;w*=al if w>0 else 1;o=math.cos(t)*sz*.55;V.append(((R+o)*ca-u*sa,(R+o)*sa+u*ca,z+w))
    for i in range(rs):
        for j in range(sg):F.append((b0+i*sg+j,b0+(i+1)*sg+j,b0+(i+1)*sg+(j+1)%sg,b0+i*sg+(j+1)%sg))
for _ in range(560):
    gota(V,F,rng.uniform(0,TAU),rng.uniform(.08,1.5),.008+.028*rng.random()**3)
mug.append(mesh('gotas',V,F,None,None,ag))
pai=bpy.data.objects.new('pai',None);bpy.context.collection.objects.link(pai)
for o in mug:o.parent=pai
# chopeira
cr=N('cr').set(color=lin('#D9D4CC'),rough=.13,metal=1);lj=N('lj').set(color=lin('#E8681A'),rough=.25,coat=.8,coatr=.06)
cap('col',(0,1.15,-1.2),(0,1.15,3.4),.27,.27,cr,60);tor('an1',(0,1.15,2.1),.285,.03,lj,60,10,rot=(0,0,0));cap('braco',(0,1.1,2.62),(0,.1,2.62),.09,.075,cr,40);cap('corpo',(0,.02,2.5),(0,.02,2.82),.12,.11,cr,40)
cap('bico',(0,0,2.5),(0,-.02,2.06),.075,.05,cr,40);cap('pino',(0,.02,2.86),(0,.02,3.02),.04,.035,cr,24);puxador=cap('pux',(0,.02,3.06),(0,.02,3.9),.085,.13,lj,40,.6)
cv=N('cerv');h=cv.n('SeparateXYZ');cv.l(cv.obj(),h.inputs[0]);g=cv.ramp(cv.math('MULTIPLY',h.outputs[2],.7),[(.05,lin('#E8940C')),(.55,lin('#FFBE2E')),(1,lin('#FFDC78'))])
cerv=cv.set(color=g,rough=0,trans=.93,ior=1.34,emit=g,emits=.1)
es=N('esp');esp=es.set(color=lin('#FFF6E4'),rough=.6,sss=.5,sscale=.06,normal=es.bump(es.voro(38),.35,.02))
bo=N('bol').set(color=(1,.95,.8),rough=0,emit=(1,.86,.5),emits=.5)
bub=[(random.Random(i).uniform(0,TAU),random.Random(i+99).uniform(.05,.55),random.Random(i+7).random(),.007+.011*random.Random(i+3).random()) for i in range(110)]
esc_=[(random.Random(i+50).uniform(math.pi*1.05,math.pi*1.95),random.Random(i+70).random(),.03+.02*random.Random(i).random()) for i in range(12)]
S.bggrad([(0,(.02,.012,.008)),(.42,(.10,.05,.022)),(.5,(.55,.30,.12)),(.56,(.16,.08,.04)),(.78,(.05,.03,.02)),(1,(.75,.6,.42))],1.0);S.area((-3.2,-3,3.6),(0,0,1),1.6,520,(1,.95,.88));S.area((3.6,-1,2),(0,0,1),1.2,220,(1,.72,.42));S.area((.4,3.6,1.2),(0,0,.9),2.4,560,(1,.84,.55));S.area((0,-5,.2),(0,0,.8),1.4,40)
S.cam((0,-8.6,2.35),(0,0,1.34),74);s.render.film_transparent=True;s.cycles.film_transparent_glass=True;s.cycles.film_transparent_roughness=.2;s.cycles.max_bounces=14;s.cycles.transmission_bounces=12;s.render.use_persistent_data=True
def quadro(k):
    f=k/(NF-1);tmp=[];nivel=.17+1.12*e01(.06,.72,f)**.92 if f>.05 else 0;pai.rotation_euler.z=math.radians(-250+235*e01(0,1,f)) ;jorro=e01(.03,.06,f)*(1-e01(.68,.71,f))
    puxador.rotation_euler.x=0
    if nivel>.18:
        tmp.append(lathe('cerveja',[(0,nivel),(Ri*.6,nivel),(Ri-.01,nivel),(Ri+.004,nivel-.012),(Ri+.004,.6*nivel+.09),(Ri+.004,.25),(Ri-.075,.165),(0,.155)],90,cerv))
        V=[];F=[]
        for a,r,ph,sz in bub:
            z=.18+((ph+f*2.6)%1)*(nivel-.2)
            if z<nivel-.03:gota2(V,F,(r*math.cos(a),r*math.sin(a),z),sz)
        if V:tmp.append(mesh('bolhas',V,F,None,None,bo))
        cr_=e01(.55,.95,f);topo=nivel+.05+.10*e01(.08,.5,f)+.05*cr_;sobe=max(0,topo-H+.02)
        dome=.36*e01(.6,.98,f)
        R=Ri+.003;prf=resample([(0,topo+dome,1),(R*.45,topo+dome*.93,1),(R*.8,topo+dome*.62,1),(R*(1+.16*cr_),topo+dome*.22,1),(R*(1+.10*cr_) if topo>H-.05 else R,max(topo-.03,nivel),1),(R,min(topo-.06,nivel+.01) if topo<H else nivel+.01,1),(R*.6,nivel-.004,1),(0,nivel-.004,1)],46)
        def ff(x,y,z,r,a,h):
            d=.085*fbm(x*1.3,y*1.3,z+f*1.5,2.6,5,5)*(.35+cr_);q=1+(d*.8 if z>H-.02 else 0);return (x*q,y*q,z+(d if z>nivel+.03 else 0))
        tmp.append(disc('espuma',prf,120,ff,esp))
        if f>.74:
            q=e01(.74,1,f);o=sauce('escorre','#FFF6E4',5,Ro+.03,.12,.62*q,.6,1.35);o.data.materials.clear();o.data.materials.append(esp);o.location.z=H-.05;tmp.append(o)
    if jorro>.05:
        b=max(nivel,.16);tmp.append(sweep('jorro',[(.012*math.sin(i*.9+f*40),-.02+.01*math.cos(i*.7+f*31),2.08-(2.08-b)*i/24) for i in range(25)],lambda t:.047*jorro*(1-.28*t),18,None,None,cerv))
    V=[];F=[]
    for a,ph,sz in esc_:
        z=1.45-((ph+f*.85)%1)*1.35;gota(V,F,a-pai.rotation_euler.z,z,sz,2.6)
    o=mesh('escorrendo',V,F,None,None,ag);o.parent=pai;tmp.append(o)
    S.shot(os.path.join(D,'%03d.png'%k),int(880*esc),int(1100*esc),spp,True)
    for o in tmp:
        d=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(d)
def gota2(V,F,c,r):
    b0=len(V)
    for i in range(5):
        t=math.pi*i/4
        for j in range(6):
            b=TAU*j/6;V.append((c[0]+r*math.sin(t)*math.cos(b),c[1]+r*math.sin(t)*math.sin(b),c[2]+r*math.cos(t)))
    for i in range(4):
        for j in range(6):F.append((b0+i*6+j,b0+(i+1)*6+j,b0+(i+1)*6+(j+1)%6,b0+i*6+(j+1)%6))
t=time.time()
for k in range(ini,fim,passo):quadro(k);print('Q',k,round(time.time()-t,1),flush=True)
