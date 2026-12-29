"""Fotos paradas: lanches recortados, ingredientes e cenas. uso: -- <lanches|ing|cenas>"""
import sys,os,time,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S;which=sys.argv[-1];s=S.reset();from extras import *
R=json.load(open(os.path.join(os.path.dirname(OUT),'..','..','src','recipes.json'),encoding='utf8'));ALT=R['alt'];REC={l['id']:l['camadas'] for l in R['lanches']}
F={'pao_base':bun_bottom,'carne':patty,'frango':chicken,'cheddar':lambda:cheese('cheddar','#F59A17',1),'prato':lambda:cheese('prato','#F7CF63',4),'alface':lettuce,'tomate':tomato,'picles':pickles,'cebola':onion,'bacon':bacon,'cebola_car':caramel,'maionese':lambda:sauce('maionese','#FBF0D8',3,.9,.07,.05),'molho':lambda:sauce('molho','#EFA878',9),'barbecue':lambda:sauce('barbecue','#4A150A',14,.95,.06,.26,.12)}
CA={}
def novo(k):
    b=k.rstrip('0123456789')
    if b not in CA:
        if b=='pao_cima':a,g=bun_top();CA[b]=join('pao_cima',[a,g])
        else:CA[b]=F[b]()
        CA[b].location=(0,0,-50)
    o=CA[b].copy();bpy.context.collection.objects.link(o);return o
GI={'cheddar':.62,'prato':.45,'prato2':1.1,'carne2':1.8,'bacon':.25,'bacon2':1.7,'pao_cima':.6}
def lanche(i,at=(0,0,0),rz=0,esc=1):
    e=bpy.data.objects.new('L',None);bpy.context.collection.objects.link(e);z=0;L=[e]
    for k in REC[i]:
        o=novo(k);o.parent=e;o.location=(0,0,z);o.rotation_euler=(0,0,GI.get(k,0));L.append(o);z+=.68 if k=='pao_cima' else ALT[k.rstrip('0123456789')]
    if i=='piscina':
        for o in (plate(),pool(),crumbs('farofa',150,lambda r:(lambda a,d:(d*math.cos(a),d*math.sin(a),.235))(r.uniform(0,TAU),r.uniform(1.12,1.7)))):o.parent=e;o.location.z=R['prato'];L.append(o)
        for q,(n,c,d) in enumerate(R['batatas']):
            o=fry(q+1,(.95,.8,1.05)[n]);o.parent=e;o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((d[0],-d[2],d[1])).to_track_quat('X','Z');o.location=(c[0],-c[2],c[1]);L.append(o)
    e.location=at;e.rotation_euler.z=rz;e.scale=(esc,)*3;return z,L
def luzes(k=1,fundo=(.9,.55,.28)):
    S.bggrad([(0,(.10,.05,.03)),(.45,(.35,.2,.1)),(.56,fundo),(1,(.95,.8,.62))],.55*k);S.area((-3.6,-4,5),(0,0,.8),2.6,430*k,(1,.93,.84));S.area((4.2,-1.6,2.6),(0,0,.8),1.6,180*k,(1,.76,.5));S.area((1,4.6,3.6),(0,0,1),2.2,430*k,(1,.87,.64))
t=time.time()
if which=='lanches':
    luzes();
    for i in REC:
        if os.environ.get('SO') and i not in os.environ['SO']:continue
        z,L=lanche(i);p=i=='piscina';S.cam((0,-9,(3.6 if p else 1.9)),(0,0,(.5 if p else z/2+.02)),(62 if p else 76 if z>1.9 else 84));S.shot(os.path.join(OUT,'lanche-%s.png'%i),900,800,40,True);print('OK',i,round(time.time()-t))
        for o in L:bpy.data.objects.remove(o)
elif which=='ing':
    luzes()
    for k in ('tomate','picles','bacon','alface','cebola','cheddar','pao_cima','carne','batata'):
        o=fry(2,1.6,.15) if k=='batata' else novo(k);o.location=(0,0,0);o.rotation_euler=(.5,.1,.4);S.cam((0,-7,3.2),(0,0,.1),84);S.shot(os.path.join(OUT,'ing-%s.png'%k),320,320,28,True);bpy.data.objects.remove(o)
    print('OK ing',round(time.time()-t))
else:
    def chao(cor,r=.6):
        m=N('chao');n=m.noise(1.4,8,.65);n2=m.noise(9,6,.7);c=lin(cor);m.set(color=m.ramp(n,[(.3,tuple(v*.55 for v in c)),(.7,c)]),rough=m.ramp(n2,[(.3,(r*.6,)*3),(.7,(r,)*3)]),normal=m.bump(n2,.25,.03));pr=[(0,0,1),(5,0,1),(11,0,1),(14,.8,1),(16,4,1),(17,12,1)]
        V=[];F_=[];sg=64
        for i,(a,b,_) in enumerate(resample(pr,30)):
            for j in range(sg):q=TAU*j/sg;V.append((a*math.cos(q),a*math.sin(q),b))
        for i in range(29):
            for j in range(sg):F_.append((i*sg+j,(i+1)*sg+j,(i+1)*sg+(j+1)%sg,i*sg+(j+1)%sg))
        mesh('chao',V,F_,None,None,m.m)
    def dof(o,f,d):o.data.dof.use_dof=True;o.data.dof.focus_distance=d;o.data.dof.aperture_fstop=f
    T={'salad':('saladbacon','#8A3410',(3.0,-6.4,1.5),1.02,62,(800,1000)),'double':('double','#1D1613',(-2.6,-6.6,1.1),1.0,62,(800,1000)),'chicken':('chicken','#A31C0B',(2.2,-6.8,2.2),.85,66,(800,1000)),'piscina':('piscina','#B4500F',(1.4,-8.2,5.2),.45,66,(1100,880))}
    for n,(i,cor,c,z,ln,(w,h)) in T.items():
        if os.environ.get('SO') and n not in os.environ['SO']:continue
        for o in list(bpy.data.objects):
            if o.name.startswith(('chao','a','c')) and o.type in('LIGHT','CAMERA') or o.name.startswith('chao'):bpy.data.objects.remove(o)
        chao(cor);luzes(.92,(.5,.24,.1));_,L=lanche(i,(0,0,-R['prato']+.01 if i=='piscina' else 0));q=S.cam(c,(0,0,z),ln);dof(q,.11 if n!='piscina' else .2,Vector(c).length-.7);S.shot(os.path.join(OUT,'cena-%s.png'%n),w,h,48);print('OK',n,round(time.time()-t),flush=True)
        for o in L:bpy.data.objects.remove(o)
    for n,cor in (('casquinha','#D97C6C'),('shake','#E9A04A')):
        if os.environ.get('SO') and n not in os.environ['SO']:continue
        for o in list(bpy.data.objects):
            if o.type in('LIGHT','CAMERA') or o.name.startswith('chao'):bpy.data.objects.remove(o)
        chao(cor);luzes(.95,(.9,.6,.45));L=cone() if n=='casquinha' else shake();dz=2.4 if n=='casquinha' else 1.62
        for o in L:o.location.z+=dz
        if n=='casquinha':
            for o in L:o.rotation_euler.y=.0
        q=S.cam((1.2,-9.5,2.9),(0,0,2.05),62);S.shot(os.path.join(OUT,'cena-%s.png'%n),800,1000,48);print('OK',n,round(time.time()-t),flush=True)
        for o in L:bpy.data.objects.remove(o)
