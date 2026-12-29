"""Vídeos em ciclo. uso: -- <chapa|cheddar> <ini> <fim> <passo> <amostras> <escala>"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S;which=sys.argv[-6];s=S.reset();from extras import *
ini,fim,passo,spp,esc=int(sys.argv[-5]),int(sys.argv[-4]),int(sys.argv[-3]),int(sys.argv[-2]),float(sys.argv[-1]);NF=72;D=os.path.join(OUT,which);os.makedirs(D,exist_ok=True)
def emis(n,c,f):
    m=N(n);return m.set(color=(0,0,0),emit=lin(c),emits=f,rough=1)
def fumaca(n,x,y,w,h,z,dens):
    m=N(n);t=m.t;uv=m.n('TexCoord');mp=m.n('Mapping');m.l(uv.outputs['UV'],mp.inputs['Vector']);mp.inputs['Scale'].default_value=(1.6,1.1,1);nz=m.n('TexNoise',noise_dimensions='4D');nz.inputs['Scale'].default_value=2.4;nz.inputs['Detail'].default_value=6;nz.inputs['Distortion'].default_value=.9;m.l(mp.outputs[0],nz.inputs['Vector'])
    sp=m.n('SeparateXYZ');m.l(uv.outputs['UV'],sp.inputs[0]);bx=m.math('SUBTRACT',1,m.math('POWER',m.math('ABSOLUTE',m.math('SUBTRACT',m.math('MULTIPLY',sp.outputs[0],2),1)),1.6));by=m.math('MULTIPLY',m.ramp(sp.outputs[1],[(0,(0,0,0)),(.14,(1,1,1)),(1,(0,0,0))]),1)
    f=m.math('MULTIPLY',m.math('MULTIPLY',bx,by),m.ramp(nz.outputs[0],[(.46,(0,0,0)),(.74,(1,1,1))]));f=m.math('MULTIPLY',f,dens);e=m.n('Emission');e.inputs[0].default_value=(1,.72,.46,1);e.inputs[1].default_value=1.1;tr=m.n('BsdfTransparent');mx=m.n('MixShader');m.l(f,mx.inputs[0]);m.l(tr.outputs[0],mx.inputs[1]);m.l(e.outputs[0],mx.inputs[2]);m.l(mx.outputs[0],m.out.inputs[0])
    o=mesh(n,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],None,m.m);o.visible_shadow=False;return mp,nz
def dof(o,f,d):o.data.dof.use_dof=True;o.data.dof.focus_distance=d;o.data.dof.aperture_fstop=f
rng=random.Random(9)
bk=[(rng.uniform(-9,9),rng.uniform(5,11),rng.uniform(-.5,5.5),rng.uniform(.1,.26),rng.choice(['#FF8A2A','#FFB65C','#E8501A'])) for _ in range(34)]
if which=='chapa':
    m=N('aco');n1=m.noise(1.3,8,.7);n2=m.noise(16,6,.7);m.set(color=m.ramp(n1,[(.32,lin('#0D0A08')),(.68,lin('#2C211A'))]),metal=.75,rough=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.6),m.math('MULTIPLY',n2,.4)),[(.38,(.12,)*3),(.62,(.5,)*3)]),normal=m.bump(n2,.22,.02));mesh('aco',[(-16,-7,0),(16,-7,0),(16,16,0),(-16,16,0)],[(0,1,2,3)],None,None,m.m)
    ob=[]
    for x,y,r,q in ((0,0,.3,1),(2.85,1.7,1.7,0),(-2.8,1.6,3.1,1),(.7,3.8,4,0)):
        o=patty();o.location=(x,y,.02);o.rotation_euler.z=r;ob.append(o)
        if q:c=cheese('cheddar','#F59A17',int(x*3));c.location=(x,y,.31);c.rotation_euler.z=r+.45
    gm=N('gordura').set(color=(1,.72,.36),rough=.02,trans=.9,ior=1.4);oleo=rough_disc('oleo',1.2,.018,gm.m if hasattr(gm,'m') else gm,5,.002,.2,160,24)
    fogo=[emis('br%d'%i,c,f) for i,(c,f) in enumerate((('#FF7A1C',38),('#FFB347',52),('#FF4A12',30)))];BR=[(rng.uniform(-3.4,3.4),rng.uniform(-1.6,3),rng.random(),rng.randint(1,2),rng.uniform(.006,.015),rng.uniform(0,6),rng.randrange(3)) for _ in range(120)];BO=[(rng.uniform(0,TAU),rng.uniform(1.03,1.3),rng.random(),rng.randint(2,4),rng.uniform(.02,.055)) for _ in range(90)]
    fu=[fumaca('f%d'%i,*a) for i,a in enumerate(((-.3,.4,3.6,3.6,.2,.5),(2.4,2.2,4,4,.2,.6),(-2.6,2.6,4,4,.2,.6)))]
    S.bggrad([(0,(.02,.01,.006)),(.48,(.12,.045,.015)),(.56,(.05,.02,.01)),(1,(.10,.06,.04))],1);S.area((-3.4,-2.6,4.2),(0,0,.2),2.0,300,(1,.88,.72));S.area((3.2,4.6,1.6),(0,0,.2),2.6,260,(1,.45,.14));S.area((-4,5,2.2),(0,0,.2),2,230,(1,.55,.2))
    cm=S.cam((0,-6.4,2.2),(0,0,.25),52);s.view_layers[0].cycles.use_denoising=True
else:
    chao=N('mesa');n1=chao.noise(1.6,8,.65);chao.set(color=chao.ramp(n1,[(.3,lin('#1A0B06')),(.7,lin('#3E1609'))]),rough=.35);mesh('mesa',[(-16,-7,-.4),(16,-7,-.4),(16,16,-.4),(-16,16,-.4)],[(0,1,2,3)],None,None,chao.m)
    plate().location.z=-.37;p=pool();p.location.z=-.37;p.data.materials.clear();p.data.materials.append(mat_col('poca',.13,.35,.6,(1,.5,.15),color=lin('#EE8204')));bun_bottom();c=patty();c.location.z=.27;sauce('maionese','#FBF0D8',3).location.z=.25;b2,g2=bun_top();b2.parent=g2.parent=None
    for o in (b2,g2):o.location=(2.9,1.5,.02);o.rotation_euler=(0,-.9,.6)
    ch=mat_col('queijo',.13,.35,.6,(1,.5,.15),color=lin('#EE8204'));Dp=[(.3,.72,.17),(1.35,.5,.12),(2.2,.95,.2),(3.1,.6,.13),(3.85,.88,.19),(4.55,1.0,.22),(5.35,.7,.15)]
    S.bggrad([(0,(.03,.015,.01)),(.5,(.22,.09,.03)),(.58,(.08,.03,.015)),(1,(.3,.2,.13))],1);S.area((-3.4,-3.6,4.6),(0,0,.5),2.2,330,(1,.93,.8));S.area((4,-1,2.6),(0,0,.5),1.6,150,(1,.72,.42));S.area((1,4.6,2.6),(0,0,.6),2.4,250,(1,.72,.4));cm=S.cam((0,-7.6,2.5),(0,0,.62),60)
bo=[emis('bk%d'%i,c,3.2) for i,c in enumerate(('#FF8A2A','#FFB65C','#E8501A'))]
for i,(x,y,z,r,c) in enumerate(bk):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r*.5,location=(x,y+2,z));bpy.context.object.data.materials.append(bo[i%3])
s.render.use_persistent_data=False
def esfera(V,F,c,r,a=4,b=6):
    b0=len(V)
    for i in range(a+1):
        t=math.pi*i/a
        for j in range(b):q=TAU*j/b;V.append((c[0]+r*math.sin(t)*math.cos(q),c[1]+r*math.sin(t)*math.sin(q),c[2]+r*math.cos(t)))
    for i in range(a):
        for j in range(b):F.append((b0+i*b+j,b0+(i+1)*b+j,b0+(i+1)*b+(j+1)%b,b0+i*b+(j+1)%b))
def quadro(k):
    f=k/NF;tmp=[];w=TAU*f
    if which=='chapa':
        A=math.sin(w);cm.location=(1.0*A,-5.5+.3*math.cos(w),1.95+.12*math.cos(w));cm.rotation_euler=(Vector((0,.1,.3))-cm.location).to_track_quat('-Z','Y').to_euler();dof(cm,.2,(cm.location-Vector((0,-.9,.3))).length)
        for g in range(3):
            V=[];F=[]
            for x,y,ph,n,sz,q,cc in BR:
                if cc!=g:continue
                t=(ph+f*n)%1;esfera(V,F,(x+.4*math.sin(q+t*5),y+.3*math.cos(q+t*4),.05+t*3.4),sz*math.sin(math.pi*min(1,t*1.02))**.5+.0005,3,5)
            tmp.append(mesh('b',V,F,None,None,fogo[g]))
        V=[];F=[]
        for a,r,ph,n,sz in BO:
            t=(ph+f*n)%1;R=sz*(t/.8 if t<.8 else 0)
            if R>.002:esfera(V,F,(r*math.cos(a),r*math.sin(a),.022),R,6,10)
        tmp.append(mesh('g',V,F,None,None,gm.m if hasattr(gm,'m') else gm))
        for i,(mp,nz) in enumerate(fu):nz.inputs['W'].default_value=.9*math.sin(w)+i*3;mp.inputs['Location'].default_value=(.5*math.cos(w),-.55+.35*math.sin(w)-i,.9*math.cos(w))
    else:
        cm.location=(.7*math.sin(w),-7.4,2.5+.15*math.cos(w));cm.rotation_euler=(Vector((0,0,.62))-cm.location).to_track_quat('-Z','Y').to_euler();dof(cm,.12,(cm.location-Vector((0,-1,.5))).length);R=1.13;T=.13
        pr=resample(catmull([(0,T*1.5,1),(R*.18,T*1.35,1),(R*.5,T*1.02,1),(R*.85,T,1),(R*.97,T*.8,1),(R,T*.4,1),(R*.96,0,1),(R*.7,0,1),(0,0,1)],7),64)
        def ff(x,y,z,r,a,h):
            g=sum(l*math.exp(-(((a-c+math.pi)%TAU-math.pi)/q)**2) for c,l,q in Dp);k_=smooth(.74,1,r/R);des=k_*k_*.74*1.3*g/(1+.35*g);ond=.02*math.sin(r*13-w*2)*math.exp(-r*1.6)*(1 if z>.05 else 0);bo_=.034*math.sin(des*13-w*2+a*3)*k_*min(1,g*1.6);rr=r*(1+k_*(.02+.05*fbm(math.cos(a)*2,math.sin(a)*2,0,1.5,3,8)+.12*min(1,g)))+bo_
            return (rr*math.cos(a),rr*math.sin(a),z-des-.02*k_+ond+.02*fbm(x,y,0,3,3,4))
        o=disc('capa',pr,200,ff,ch);o.location.z=.53;tmp.append(o)
        pts=[];n=70
        for i in range(n+1):t=i/n;zz=5.2-(5.2-.66)*t;am=.05*smooth(.0,.7,t);pts.append((am*math.sin(t*9-w)+.0,am*math.cos(t*7-w)*.7,zz))
        def rd(t):return (.17-.055*t)*(1+.10*math.sin(t*26-w*3)+.06*math.sin(t*41-w*5))+.24*max(0,(t-.93)/.07)**2
        tmp.append(sweep('fio',pts,rd,36,lambda b,t:1+.12*math.cos(b*2+t*6-w),None,ch))
    S.shot(os.path.join(D,'%03d.png'%k),int(1600*esc),int(900*esc),spp)
    for o in tmp:
        d=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(d)
t=time.time()
for k in range(ini,fim,passo):quadro(k);print('Q',k,round(time.time()-t,1),flush=True)
