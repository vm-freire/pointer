"""Casquinha, milkshake, caneca, chopeira e moto."""
from food import *
from mathutils.bvhtree import BVHTree
def sweep(name,path,rad,cs,shape=None,col=None,mat=None,cap=True):
    """Tubo ao longo de pontos. rad(t), shape(b,t)->fator, col(b,t)->cor linear."""
    n=len(path);V=[];C=[];F=[];P=[Vector(p) for p in path];up=Vector((0,0,1));pu=None
    for i,p in enumerate(P):
        d=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized();t=i/(n-1)
        if pu is None:s=d.cross(up);s=s if s.length>.05 else d.cross(Vector((1,0,0)));u=s.cross(d).normalized()
        else:u=(pu-d*pu.dot(d)).normalized()
        pu=u;s=d.cross(u);r=rad(t)
        for k in range(cs):
            b=TAU*k/cs;q=r*(shape(b,t) if shape else 1);V.append(p+(s*math.cos(b)+u*math.sin(b))*q)
            if col:C.append(col(b,t))
    for i in range(n-1):
        for k in range(cs):F.append((i*cs+k,(i+1)*cs+k,(i+1)*cs+(k+1)%cs,i*cs+(k+1)%cs))
    if cap:F.append(tuple(range(cs)));F.append(tuple((n-1)*cs+k for k in range(cs))[::-1])
    return mesh(name,V,F,None,C or None,mat)
def swirl(name,R,H,turns,tube,cols,mat,z0=0,lobes=7,step=44):
    """A primeira volta é um anel fechado, apoiado na boca do recipiente; só depois ele sobe."""
    n=int(turns*step);pts=[];sob=lambda t:max(0,(t*turns-1.02)/(turns-1.02))
    for i in range(n+1):
        t=i/n;a=TAU*turns*t;q=sob(t);r=R*(1-q)**.82;pts.append((r*math.cos(a),r*math.sin(a),z0+H*(q**.95)))
    a0,a1=[lin(c) for c in cols]
    rad=lambda t:tube*(1-.92*sob(t)**1.15)*min(1,.86+t*6)
    o=sweep(name,pts,rad,28,lambda b,t:1+(.03+.05*smooth(0,.25,sob(t)))*math.cos(b*lobes+t*30),lambda b,t:mix(a0,a1,smooth(-.12,.12,math.sin(b+.5+t*4))),mat)
    core=[(R*.75*(1-t)**.9,0,0) for t in (0,)]
    pr=[(0,z0+H*.86,1)]+[(R*1.02*(1-t)**.8,z0+H*t,1) for t in (.8,.6,.4,.2,.05)]+[(R*.9,z0-tube*.5,1),(0,z0-tube*.5,1)]
    c=disc(name+'_n',pr,40,None,mat,lambda *k:a0);return join(name,[o,c])
def sobre(ob):
    """Altura da superfície de ob em (x,y): serve para assentar calda e granulado."""
    m=ob.data;b=BVHTree.FromPolygons([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
    def z(x,y):
        h=b.ray_cast(Vector((x,y,9)),Vector((0,0,-1)))[0];return h.z if h else None
    return z
def calda(ob,R,cor,seed=12,T=.045):
    """Calda que escorre seguindo o creme."""
    alt=sobre(ob);rng=random.Random(seed);G=[(i/7*TAU+rng.uniform(-.25,.25),rng.uniform(.35,1),rng.uniform(.10,.17)) for i in range(7)];rs,sg=34,140;H=[];P=[]
    for i in range(rs+1):
        t=i/rs;l=[]
        for j in range(sg):
            a=TAU*j/sg;g=sum(c*math.exp(-(((a-d+math.pi)%TAU-math.pi)/w)**2) for d,c,w in G);r=(R*(.74+.05*math.sin(a*3+1))+R*.42*min(1,g))*t;x,y=r*math.cos(a),r*math.sin(a);l.append(alt(x,y) or 0);P.append((x,y,t))
        H.append(l)
    for _ in range(5):H=[[(H[i][j]*2+H[max(0,i-1)][j]+H[min(rs,i+1)][j]+H[i][j-1]+H[i][(j+1)%sg])/6 for j in range(sg)] for i in range(rs+1)]
    bi=int(rs*.36);bz=sum(H[bi])/sg-.02
    V=[(x,y,bz+T if t<.36 else max(H[k//sg][k%sg],(alt(x,y) or 0))+T*math.sqrt(max(0,1-t**5))-.02*(t>.99)) for k,(x,y,t) in enumerate(P)]
    F=[(i*sg+j,(i+1)*sg+j,(i+1)*sg+(j+1)%sg,i*sg+(j+1)%sg) for i in range(rs) for j in range(sg)]
    return mesh('calda',V,F,None,None,mat_col('calda',.12,.35,.5,color=lin(cor)))
def cone():
    H,R=2.35,.62;rs,sg=78,176;V=[];C=[];F=[];lo,hi,dk=lin('#C98638'),lin('#EDBB6C'),lin('#8F5218')
    for i in range(rs+1):
        t=i/rs;r=.045+(R-.045)*t;z=-H+H*t;s=t*H
        for j in range(sg):
            a=TAU*j/sg;u=a/TAU*16;v=s*3.6;g=max(1-abs((u+v)%1-.5)*7,1-abs((u-v)%1-.5)*7,0);g=min(1,g*1.5)
            if t>.93:g=1
            rr=r+.03*g+(.035*smooth(.92,.96,t));n=.5+.5*noise.noise(Vector((math.cos(a)*3,math.sin(a)*3,z*2)))
            V.append((rr*math.cos(a),rr*math.sin(a),z));C.append(mix(mix(dk,lo,.35+.65*n),hi,g*.85))
    for i in range(rs):
        for j in range(sg):F.append((i*sg+j,i*sg+(j+1)%sg,(i+1)*sg+(j+1)%sg,(i+1)*sg+j))
    F.append(tuple(range(sg))[::-1]);k=mat_col('casca',.55);corpo=mesh('casca',V,F,None,C,k)
    # luva de papel com a marca
    V=[];U=[];F=[];sg=96
    for i in range(9):
        t=i/8;z=-H-.05+t*1.62;r=.07+(R+.05)*((z+H)/H if z>-H else 0)+.012
        for j in range(sg+1):a=TAU*j/sg;V.append((r*math.cos(a),r*math.sin(a),z+(.02*math.sin(a*2) if i==8 else 0)));U.append((j/sg,t))
    for i in range(8):
        for j in range(sg):F.append((i*(sg+1)+j,i*(sg+1)+j+1,(i+1)*(sg+1)+j+1,(i+1)*(sg+1)+j))
    l=mesh('luva',V,F,U,None,mat_img('luva',os.path.join(OUT,'t_casquinha.png'),.6))
    s=swirl('sorvete',.415,1.42,4.3,.35,('#FFF4E2','#EE8FA0'),mat_col('sorvete',.38,.35,.15,(1,.6,.5)),.17,6);return [corpo,l,s]
def lathe(name,prof,sg,mat,colfn=None):return disc(name,[(r,z,1) for r,z in prof],sg,None,mat,colfn)
def glass_mat(name='vidro',rough=.02,col=(1,1,1)):
    m=N(name);return m.set(color=col,rough=rough,trans=1,ior=1.47)
def shake():
    g=[(0,-1.62),(.40,-1.62),(.46,-1.58),(.47,-1.5),(.45,-1.42),(.5,-1.2),(.60,-.4),(.68,.5),(.715,.92),(.735,.96),(.72,.98),(.695,.95),(.655,.5),(.575,-.4),(.475,-1.2),(.40,-1.3),(0,-1.32)]
    gl=lathe('copo',g[::-1],72,glass_mat());a,b,c=lin('#E9BE9C'),lin('#FBE3C8'),lin('#43190B');rng=random.Random(3);D=[(rng.uniform(0,TAU),rng.uniform(.4,1.9),rng.uniform(.07,.16)) for _ in range(11)]
    def cf(x,y,z,r,an,h):
        n=.5+.5*fbm(x*1.2,y*1.2,z*.8,1.6,3,4);k=0
        for d,l,w in D:
            da=abs((an-d+math.pi)%TAU-math.pi);k=max(k,smooth(w,w*.55,da+.02*math.sin(z*9))*smooth(.86-l-.12,.86-l+.05,z))
        k=max(k,smooth(.74,.84,z+.05*math.sin(an*5)));return mix(mix(a,b,n),c,k*.95)
    pr=resample([(0,.9,1),(.4,.9,1),(.675,.88,1),(.645,.5,1),(.565,-.4,1),(.465,-1.2,1),(.39,-1.29,1),(0,-1.3,1)],64)
    bd=disc('shake',pr,120,None,mat_col('shake',.35,.3,.1),cf)
    wh=swirl('chantilly',.385,.92,3.35,.36,('#FFF8EA','#FFF1DC'),mat_col('chantilly',.45,.35,.05),1.1,8)
    alt=sobre(wh);ca=calda(wh,.57,'#3A1408')
    def pl(r):
        a=r.uniform(0,TAU);d=r.uniform(.4,.69);x,y=d*math.cos(a),d*math.sin(a);return (x,y,(alt(x,y) or 1.2)+.008)
    cr=crumbs('granulado',46,pl,6,('#8A4A1C','#B9702A','#5C2C10','#D9A05A'),(.025,.055))
    o,cc=lin('#E8681A'),lin('#F8E7C4');st=sweep('canudo',[(.16+.30*t,-.1-.05*t,-.6+3.2*t) for t in [i/150 for i in range(151)]],lambda t:.062,20,None,lambda b,t:mix(o,cc,1 if ((t*9+b/TAU)%1)>.5 else 0),mat_col('canudo',.35))
    return [bd,wh,ca,cr,st,gl]
def cap(name,p1,p2,r1,r2,mat,cs=18,sy=1):
    p1,p2=Vector(p1),Vector(p2);d=(p2-p1).length;pts=[];n=7
    pr=[(max(0,r1*math.sin(math.pi/2*i/n)),-r1*math.cos(math.pi/2*i/n)) for i in range(n+1)]+[(r2*math.cos(math.pi/2*i/n),d+r2*math.sin(math.pi/2*i/n)) for i in range(n+1)]
    o=disc(name,[(r,z,1) for r,z in reversed(pr)],cs,None,mat);o.scale=(1,sy,1);o.matrix_world=Matrix.Translation(p1)@(p2-p1).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1,sy,1,1));return applyall(o)
def rbox(name,c,s,mat,r=.05,seg=3,rot=None,taper=None):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.scale=s;bpy.ops.object.transform_apply(scale=True)
    if taper:
        for v in o.data.vertices:
            if v.co.x<0:v.co.y*=taper[0];v.co.z*=taper[1]
    mod(o,'BEVEL',width=r,segments=seg,limit_method='NONE');o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.location=c
    if rot:o.rotation_euler=rot
    o.data.materials.clear();o.data.materials.append(mat);return applyall(o)
def tor(name,c,R,r,mat,a=52,b=14,rot=(math.pi/2,0,0),sc=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=a,minor_segments=b);o=bpy.context.object;o.name=name;o.scale=sc;o.rotation_euler=rot;o.location=c;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(mat);return applyall(o)
def moto():
    M=lambda n,c,r,metal=0,coat=0,**k:N(n).set(color=lin(c),rough=r,metal=metal,coat=coat,coatr=.08,**k)
    pn=M('pneu','#17130F',.85);ar=M('aro','#C9C2B6',.25,1);lj=M('lataria','#E8681A',.28,0,.8);pt=M('preto','#1D1916',.5);cr=M('cromado','#D8D2C8',.16,1);mt=M('motor','#6B645B',.42,.9);bk=M('banco','#241C17',.6)
    jq=M('jaqueta','#2B2623',.7);jl=M('detalhe','#F5A21B',.6);cl=M('calca','#33404A',.85);lv=M('luvas','#14110F',.7);cp=M('capacete','#F8E7C4',.2,0,.9);vs=M('viseira','#0B0A0A',.06,.2,1);fr=M('farol','#FFF1C9',.2);fr2=M('lanterna','#D8120A',.25)
    nf_=fr.node_tree.nodes;b=next(q for q in nf_ if q.type=='BSDF_PRINCIPLED');b.inputs['Emission Color'].default_value=(1,.86,.55,1);b.inputs['Emission Strength'].default_value=2
    body=[];wh={}
    for nm,x in (('roda_f',1.34),('roda_t',-1.2)):
        w=[tor('p',(0,0,0),.47,.135,pn,60,16,sc=(1,1,1.05)),tor('a',(0,0,0),.355,.035,ar,48,10),cap('h',(0,-.12,0),(0,.12,0),.075,.075,mt),tor('d',(0,.1,0),.19,.02,ar,36,6)]
        for i in range(5):
            a=TAU*i/5;w.append(cap('s',(.06*math.cos(a),0,.06*math.sin(a)),(.35*math.cos(a),0,.35*math.sin(a)),.034,.026,ar,10))
        o=join(nm,w);o.location=(x,0,.6);wh[nm]=o
    A=body.append
    for s in (-1,1):
        A(cap('garfo',(1.34,s*.15,.6),(.93,s*.15,1.62),.05,.045,cr));A(cap('gx',(1.17,s*.15,1.02),(.95,s*.15,1.57),.066,.066,pt));A(cap('bal',(-1.2,s*.17,.6),(-.15,s*.16,.72),.05,.06,mt));A(cap('amort',(-1.02,s*.2,.72),(-.78,s*.2,1.3),.05,.05,pt));A(tor('mola',(-.9,s*.2,1.0),.062,.018,jl,20,8,rot=(0,.4,0)))
        A(cap('guid',(.86,s*.08,1.7),(.70,s*.5,1.8),.028,.028,cr));A(cap('punho',(.71,s*.46,1.79),(.64,s*.68,1.79),.045,.045,pt));A(cap('esph',(.78,s*.4,1.8),(.84,s*.52,2.08),.014,.014,cr,8));A(rbox('esp',(.85,s*.55,2.13),(.03,.22,.14),pt,.03));A(cap('ped',(.02,s*.16,.52),(.02,s*.4,.52),.03,.03,cr,10));A(cap('pisca',(.98,s*.2,1.42),(.98,s*.33,1.42),.02,.05,jl,10))
    A(tor('para',(1.34,0,.6),.63,.0,lj)) if False else None
    V=[];F=[];n=22
    for i in range(n+1):
        a=math.radians(20+125*i/n)
        for j in range(7):
            u=(j/6-.5)*2;r=.67-.05*u*u;V.append((1.34+r*math.cos(a),u*.15,.6+r*math.sin(a)))
    for i in range(n):
        for j in range(6):F.append((i*7+j,(i+1)*7+j,(i+1)*7+j+1,i*7+j+1))
    f=mesh('paralama',V,F,None,None,lj);mod(f,'SOLIDIFY',thickness=.03);A(f);g=f.copy();g.data=f.data.copy();bpy.context.collection.objects.link(g);g.location=(-2.54,0,0);applyall(g)
    A(g)
    t=cap('tanque',(.02,0,1.36),(.52,0,1.44),.25,.30,lj,28,.86);A(t);A(cap('tampa',(.42,0,1.70),(.42,0,1.76),.07,.07,cr));A(rbox('lat',(-.45,0,1.13),(.95,.36,.34),lj,.1,4,(0,.12,0),(.55,.5)));A(rbox('banco',(-.52,0,1.42),(1.15,.42,.17),bk,.08,4,(0,.05,0),(.8,.9)))
    A(rbox('bloco',(.12,0,.78),(.62,.34,.42),mt,.08));A(cap('cil',(.28,0,.86),(.52,0,1.12),.17,.17,mt))
    for i in range(5):A(tor('al%d'%i,(.31+.042*i,0,.90+.046*i),.175,.018,ar,30,6,rot=(0,math.radians(43),0)))
    A(cap('carter',(.12,-.18,.72),(.12,.18,.72),.2,.2,mt));A(rbox('quadro',(.45,0,1.02),(.09,.09,.8),pt,.03,2,(0,-.55,0)));A(cap('esc1',(.45,-.2,.8),(.1,-.27,.5),.05,.05,cr));A(cap('esc2',(.1,-.27,.5),(-.5,-.28,.55),.05,.06,cr));A(cap('esc3',(-.5,-.28,.55),(-1.35,-.3,.74),.09,.105,cr,22))
    A(cap('farolc',(.96,0,1.5),(1.1,0,1.5),.2,.21,lj,26));A(cap('farol',(1.2,0,1.5),(1.25,0,1.5),.165,.12,fr,26));A(rbox('bolha',(1.02,0,1.78),(.05,.34,.24),vs,.06,3,(0,-.5,0)));A(rbox('lant',(-1.13,0,1.24),(.07,.24,.1),fr2,.03))
    A(rbox('rack',(-1.05,0,1.56),(.75,.4,.05),cr,.02));bx=(-1.22,0,2.02);A(rbox('bau',bx,(.86,.88,.84),pt,.1,4));A(rbox('tampab',(-1.22,0,2.40),(.9,.92,.14),lj,.06,3))
    im=mat_img('marca',os.path.join(OUT,'t_bau.png'),.4)
    def quad(c,u,v):
        c,u,v=Vector(c),Vector(u),Vector(v);return mesh('q',[c-u-v,c+u-v,c+u+v,c-u+v],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],None,im,smooth_=False)
    w=.36;h=w*.36
    A(quad((-1.22,-.445,2.03),(w,0,0),(0,0,h)));A(quad((-1.22,.445,2.03),(-w,0,0),(0,0,h)));A(quad((-1.655,0,2.03),(0,-w,0),(0,0,h)))
    # piloto
    A(cap('tronco',(-.42,0,1.66),(-.12,0,2.28),.24,.27,jq,28,1.18));A(cap('gola',(-.10,0,2.44),(-.06,0,2.5),.13,.13,jl))
    A(cap('cap',(-.03,0,2.74),(.03,0,2.78),.275,.27,cp,34,.94));
    def casco(nm,a0,a1,e0,e1,R,mat,n=30,m=12,lado=False):
        V=[];F=[]
        for i in range(n+1):
            for j in range(m+1):
                a=math.radians(a0+(a1-a0)*i/n);e=math.radians(e0+(e1-e0)*j/m)
                p=(R*math.cos(e)*math.cos(a),R*math.cos(e)*math.sin(a),R*math.sin(e)) if not lado else (R*math.cos(e)*math.cos(a),R*math.sin(e),R*math.cos(e)*math.sin(a))
                V.append((p[0]+.012,p[1]*.96,p[2]+2.76))
        for i in range(n):
            for j in range(m):F.append((i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1))
        q=mesh(nm,V,F,None,None,mat);mod(q,'SOLIDIFY',thickness=.016,offset=1);return q
    A(casco('vis',-82,82,-24,24,.296,vs));A(casco('fx',38,182,-11,11,.292,lj,30,6,True))
    for s in (-1,1):
        A(cap('ombro',(-.13,s*.28,2.3),(.22,s*.5,1.98),.125,.10,jq));A(cap('braco',(.22,s*.5,1.98),(.6,s*.55,1.86),.098,.075,jq));A(tor('punhoj',(.55,s*.545,1.88),.082,.02,jl,20,8,rot=(0,1.27,0)));A(cap('mao',(.62,s*.55,1.85),(.7,s*.53,1.82),.082,.075,lv))
        A(cap('coxa',(-.38,s*.17,1.56),(.22,s*.33,1.32),.17,.13,cl));A(cap('perna',(.22,s*.33,1.32),(-.02,s*.33,.72),.125,.085,cl));A(cap('bota',(-.03,s*.33,.64),(.17,s*.34,.55),.1,.085,lv))
    b=join('moto',[q for q in body if q]);return [b,wh['roda_f'],wh['roda_t']]
