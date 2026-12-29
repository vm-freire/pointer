"""Ingredientes da Pointer. 1 unidade = raio do pão. Eixo Z para cima."""
import bpy, math, os, random
import numpy as np
from mathutils import noise, Vector, Matrix
TAU=math.tau
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); os.makedirs(OUT,exist_ok=True)

def fbm(x,y,z,s=1,o=4,seed=0):
    v=0;a=.5;f=s
    for i in range(o):
        v+=a*noise.noise(Vector((x*f+seed*7.13,y*f-seed*3.7,z*f+seed*1.9)));a*=.5;f*=2.03
    return v
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)
def mix(a,b,t): return tuple(a[i]*(1-t)+b[i]*t for i in range(3))

def mesh(name,verts,faces,uvs=None,cols=None,mat=None,attrs=None,smooth_=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in verts],[],faces);me.update()
    if uvs is not None:
        l=me.uv_layers.new(name='UVMap')
        for lp in me.loops:l.data[lp.index].uv=uvs[lp.vertex_index]
    if cols is not None:
        c=me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
        for i,k in enumerate(cols):c.data[i].color=(*k[:3],1)
        me.color_attributes.active_color=c
    for n,vals in (attrs or {}).items():
        a=me.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',[float(v) for v in vals])
    if smooth_:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    if mat:me.materials.append(mat)
    return ob
def join(name,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;o.data.name=name;return o
def mod(ob,kind,**k):
    m=ob.modifiers.new(kind,kind)
    for a,b in k.items():setattr(m,a,b)
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_apply(modifier=m.name);return ob

def disc(name,prof,segs,fn=None,mat=None,colfn=None):
    """Corpo fechado de revolução com UV azimutal (sem costura). prof: [(r,z,attr)] do polo de cima ao de baixo."""
    n=len(prof);L=[0]
    for i in range(1,n):L.append(L[-1]+math.hypot(prof[i][0]-prof[i-1][0],prof[i][1]-prof[i-1][1]))
    V=[];U=[];F=[];H=[];C=[]
    def put(r,z,a,h,l):
        x,y=r*math.cos(a),r*math.sin(a);p=(x,y,z)
        if fn:p=fn(x,y,z,r,a,h)
        V.append(p);q=.485*l/L[-1];U.append((.5+q*math.cos(a),.5+q*math.sin(a)));H.append(h)
        if colfn:C.append(colfn(*p,r,a,h))
    put(0,prof[0][1],0,prof[0][2],0)
    for i in range(1,n-1):
        for j in range(segs):put(prof[i][0],prof[i][1],TAU*j/segs,prof[i][2],L[i])
    put(0,prof[-1][1],0,prof[-1][2],L[-1]-1e-4)
    idx=lambda i,j:1+(i-1)*segs+j%segs
    for j in range(segs):F.append((0,idx(1,j),idx(1,j+1)))
    for i in range(1,n-2):
        for j in range(segs):F.append((idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)))
    e=len(V)-1
    for j in range(segs):F.append((idx(n-2,j),e,idx(n-2,j+1)))
    return mesh(name,V,F,U,C or None,mat,{'h':H})
def resample(pts,n):
    P=np.array(pts,float);d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])))]
    t=np.linspace(0,d[-1],n);return [tuple(np.interp(t,d,P[:,k])[i] for k in range(3)) for i in range(n)]
def catmull(pts,k=8):
    P=[pts[0]]+list(pts)+[pts[-1]];o=[]
    for i in range(1,len(P)-2):
        for s in range(k):
            t=s/k;o.append(tuple(.5*((2*P[i][c])+(-P[i-1][c]+P[i+1][c])*t+(2*P[i-1][c]-5*P[i][c]+4*P[i+1][c]-P[i+2][c])*t*t+(-P[i-1][c]+3*P[i][c]-3*P[i+1][c]+P[i+2][c])*t**3) for c in range(3)))
    o.append(pts[-1]);return [(max(0,r),z,h) for r,z,h in o]

# ---------- materiais ----------
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name)
        try:s.m.use_nodes=True
        except Exception:pass
        s.t=s.m.node_tree;s.t.nodes.clear()
        s.out=s.t.nodes.new('ShaderNodeOutputMaterial');s.b=s.t.nodes.new('ShaderNodeBsdfPrincipled');s.l(s.b.outputs[0],s.out.inputs[0])
    def l(s,a,b):s.t.links.new(a,b)
    def n(s,kind,**k):
        x=s.t.nodes.new('ShaderNode'+kind)
        for a,b in k.items():setattr(x,a,b)
        return x
    def attr(s,name,out='Fac'):
        a=s.n('Attribute',attribute_name=name);return a.outputs[out]
    def obj(s):return s.n('TexCoord').outputs['Object']
    def noise(s,scale,detail=6,rough=.55,dist=0,vec=None):
        x=s.n('TexNoise');x.inputs['Scale'].default_value=scale;x.inputs['Detail'].default_value=detail;x.inputs['Roughness'].default_value=rough;x.inputs['Distortion'].default_value=dist
        s.l(vec or s.obj(),x.inputs['Vector']);return x.outputs[0]
    def voro(s,scale,feature='F1',vec=None):
        x=s.n('TexVoronoi',feature=feature);x.inputs['Scale'].default_value=scale;s.l(vec or s.obj(),x.inputs['Vector']);return x.outputs[0]
    def ramp(s,f,stops):
        r=s.n('ValToRGB');e=r.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for i,(p,c) in enumerate(stops):e[i].position=p;e[i].color=(*c,1) if len(c)==3 else c
        s.l(f,r.inputs[0]);return r.outputs[0]
    def math(s,op,a,b=None):
        x=s.n('Math',operation=op)
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:s.l(v,x.inputs[i])
        return x.outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=blend)
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            elif isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
            else:s.l(v,x.inputs[i])
        return x.outputs[2]
    def bump(s,h,strength=.4,dist=.02,normal=None):
        x=s.n('Bump');x.inputs['Strength'].default_value=strength;x.inputs['Distance'].default_value=dist;s.l(h,x.inputs['Height'])
        if normal:s.l(normal,x.inputs['Normal'])
        return x.outputs[0]
    def set(s,**k):
        M={'color':'Base Color','rough':'Roughness','sss':'Subsurface Weight','coat':'Coat Weight','coatr':'Coat Roughness','spec':'Specular IOR Level','normal':'Normal','trans':'Transmission Weight','metal':'Metallic','ior':'IOR','sheen':'Sheen Weight','emit':'Emission Color','emits':'Emission Strength','sscale':'Subsurface Scale'}
        for a,v in k.items():
            i=s.b.inputs[M[a]]
            if isinstance(v,(int,float)):i.default_value=v
            elif isinstance(v,tuple):i.default_value=(*v,1)
            else:s.l(v,i)
        return s.m
def sss(m,rad):m.b.inputs['Subsurface Radius'].default_value=rad

def mat_bun():
    m=N('pao');h=m.attr('h');big=m.noise(2.2,5,.6);fine=m.noise(38,6,.7);tiny=m.noise(140,3,.6)
    f=m.math('ADD',h,m.math('MULTIPLY',m.math('SUBTRACT',big,.5),.42))
    crust=m.ramp(f,[(0,lin('#F2D9A4')),(.26,lin('#E9B868')),(.52,lin('#CF7F2C')),(.78,lin('#A9521A')),(1,lin('#8A3B12'))])
    crust=m.mix(.28,crust,m.ramp(fine,[(.3,lin('#7A3410')),(.62,lin('#FFD48A'))]),'SOFT_LIGHT')
    crumb=m.ramp(m.noise(26,8,.75),[(.32,lin('#B9702A')),(.5,lin('#F1D49A')),(.68,lin('#FFF0CC'))])
    c=m.mix(m.math('GREATER_THAN',m.math('MULTIPLY',h,-1),.05),crust,crumb)
    return m.set(color=c,rough=m.ramp(big,[(.3,(.3,)*3),(.7,(.46,)*3)]),sss=.12,sscale=.05,normal=m.bump(tiny,.12,.01,m.bump(fine,.18,.02)))
def mat_patty():
    m=N('carne');v=m.voro(11);v2=m.voro(27);n1=m.noise(5,8,.7);n2=m.noise(60,6,.7)
    f=m.math('ADD',m.math('MULTIPLY',n1,.7),m.math('MULTIPLY',v,.45))
    c=m.ramp(f,[(.22,lin('#22100A')),(.45,lin('#47220F')),(.62,lin('#6F3818')),(.85,lin('#93532A'))])
    c=m.mix(.35,c,m.ramp(n2,[(.35,lin('#140805')),(.7,lin('#B87444'))]),'OVERLAY')
    hgt=m.math('ADD',m.math('MULTIPLY',v,-.8),m.math('ADD',m.math('MULTIPLY',v2,-.35),m.math('MULTIPLY',n2,.35)))
    return m.set(color=c,rough=m.ramp(m.noise(9,4,.6),[(.35,(.36,)*3),(.65,(.72,)*3)]),coat=.1,coatr=.3,normal=m.bump(hgt,.9,.06))
def mat_chicken():
    m=N('frango');v=m.voro(9);v2=m.voro(24);n1=m.noise(4,8,.7);n2=m.noise(50,6,.7)
    c=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.55),m.math('MULTIPLY',v2,.55)),[(.2,lin('#8E3D0C')),(.42,lin('#C96A1B')),(.62,lin('#E59A3A')),(.85,lin('#F6C876'))])
    hgt=m.math('ADD',m.math('MULTIPLY',v,-.9),m.math('ADD',m.math('MULTIPLY',v2,-.6),m.math('MULTIPLY',n2,.4)))
    return m.set(color=c,rough=.55,normal=m.bump(hgt,.9,.07))
def mat_col(name,rough=.4,sub=0,coat=0,rad=(1,.4,.2),color=None,bump=None):
    m=N(name);k=dict(color=color if color else m.attr('Col','Color'),rough=rough,sss=sub,sscale=.08,coat=coat,coatr=.12)
    if bump:k['normal']=m.bump(m.noise(bump[0],5,.6),bump[1],.02)
    r=m.set(**k);sss(m,rad);return r
def mat_img(name,path,rough=.35,sub=0,coat=0,bump=0,double=False):
    m=N(name);i=m.n('TexImage');i.image=bpy.data.images.load(path);u=m.n('UVMap',uv_map='UVMap');m.l(u.outputs[0],i.inputs[0])
    k=dict(color=i.outputs[0],rough=rough,sss=sub,sscale=.06,coat=coat,coatr=.1)
    if bump:k['normal']=m.bump(i.outputs[0],bump,.02)
    return m.set(**k)

# ---------- texturas desenhadas ----------
def vnoise(n,cells,seed):
    r=np.random.default_rng(seed);g=r.random((cells+1,cells+1));x=np.linspace(0,cells,n,endpoint=False);i=x.astype(int);f=x-i;f=f*f*(3-2*f)
    a=g[i][:,i];b=g[i][:,i+1];c=g[i+1][:,i];d=g[i+1][:,i+1];fx=f[None];fy=f[:,None]
    return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
def nf(n,cells,seed,o=5):
    v=0;a=.5
    for k in range(o):
        if cells>n:break
        v=v+a*vnoise(n,cells,seed+k);a*=.5;cells*=2
    return v
def srgb(h):return np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)])
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lay(img,col,m):return img*(1-m[...,None])+srgb(col)*m[...,None]
def save_png(name,a):
    n=a.shape[0];im=bpy.data.images.new(name,n,a.shape[1] if a.ndim>2 else n);px=np.ones((n,a.shape[1],4));px[...,:3]=np.clip(a,0,1)
    im.pixels.foreach_set(px[::-1].astype(np.float32).ravel());p=os.path.join(OUT,name+'.png');im.filepath_raw=p;im.file_format='PNG';im.save();bpy.data.images.remove(im);return p
def polar(n):
    y,x=np.mgrid[0:n,0:n]/(n-1)*2-1;return np.hypot(x,y),np.arctan2(y,x),x,y
def tex_tomato(n=768):
    r,a,x,y=polar(n);w=nf(n,6,3)-.5;w2=nf(n,24,9)-.5;im=np.ones((n,n,3))*srgb('#D8351C')
    im=lay(im,'#E9583A',ss(.35,.75,nf(n,18,5)));K=6
    ang=(a/TAU*K+.12*np.sin(a*2)+.25*w)%1;ch=np.abs(ang-.5)
    cav=ss(.37,.27,ch)*ss(.27,.36,r+.12*w)*ss(.84,.74,r+.12*w)
    im=lay(im,'#B4200F',cav*.85);im=lay(im,'#F08A4A',cav*ss(.5,.75,nf(n,30,12))*.55)
    rng=random.Random(4)
    for k in range(K):
        for _ in range(11):
            aa=((k+.5+rng.uniform(-.2,.2))/K)*TAU;rr=rng.uniform(.38,.72);sx,sy=rr*math.cos(aa),rr*math.sin(aa);t=aa+rng.uniform(-.5,.5)
            u=(x-sx)*math.cos(t)+(y-sy)*math.sin(t);v=-(x-sx)*math.sin(t)+(y-sy)*math.cos(t);d=np.hypot(u/.042,v/.024)
            im=lay(im,'#C6531E',ss(1.5,1.0,d)*.5);im=lay(im,'#F3CF7C',ss(1,.75,d))
    im=lay(im,'#F2A584',ss(.17,.05,r+.2*w)*.8);im=lay(im,'#E2492D',ss(.84,.88,r)*.7);im=lay(im,'#B91A0C',ss(.94,.975,r))
    return save_png('t_tomate',im+w2[...,None]*.05)
def tex_pickle(n=512):
    r,a,x,y=polar(n);w=nf(n,6,21)-.5;im=np.ones((n,n,3))*srgb('#B9BC4E');im=lay(im,'#D6D27A',ss(.62,.2,r+.2*w));im=lay(im,'#96A338',ss(.55,.8,r+.15*w))
    ang=(a/TAU*3+.3*w)%1;im=lay(im,'#CFCB78',ss(.08,.02,np.abs(ang-.5))*ss(.62,.4,r)*.7);rng=random.Random(8)
    for k in range(34):
        aa=rng.uniform(0,TAU);rr=rng.uniform(.18,.52);sx,sy=rr*math.cos(aa),rr*math.sin(aa)
        u=(x-sx)*math.cos(aa)+(y-sy)*math.sin(aa);v=-(x-sx)*math.sin(aa)+(y-sy)*math.cos(aa);d=np.hypot(u/.07,v/.03)
        im=lay(im,'#8F9634',ss(1.4,1,d)*.6);im=lay(im,'#E9E3A4',ss(1,.7,d)*.9)
    im=lay(im,'#4F6A1C',ss(.88,.95,r+.03*w));return save_png('t_picles',im)
def tex_bacon(n=768):
    y,x=np.mgrid[0:n,0:n]/(n-1);w=nf(n,3,31)-.5;w2=nf(n,7,33)-.5;f=nf(n,90,35);v=y+.24*w+.09*w2
    im=np.ones((n,n,3))*srgb('#7A2212');im=lay(im,'#9C3A1E',ss(.4,.72,nf(n,9,37)));im=lay(im,'#5A150A',ss(.5,.75,nf(n,5,49))*.6)
    for c,wd,k0 in ((.27,.05,.75),(.6,.095,.9),(.86,.035,.6)):
        k=ss(wd,wd*.25,np.abs(v-c+.05*w2))*k0;im=lay(im,'#D08E5C',k);im=lay(im,'#EBC08C',k*ss(.5,.8,nf(n,14,int(c*100)))*.8)
    im=lay(im,'#3E0F06',np.clip(ss(.09,0,y+.05*w2)+ss(.91,1,y+.05*w2),0,1)*.9);im=lay(im,'#4A140A',ss(.56,.78,nf(n,8,41))*.45)
    return save_png('t_bacon',im+(f[...,None]-.5)*.16)

# ---------- ingredientes ----------
def sesame(surf,count,seed=2,maxa=1.05,size=.062):
    rng=random.Random(seed);pts=[];obs=[];tries=0
    while len(pts)<count and tries<9000:
        tries+=1;a=rng.uniform(0,TAU);p=maxa*math.sqrt(rng.random());P,Nn=surf(p,a)
        if all((P-q).length>size*1.75 for q in pts):
            pts.append(P);bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6);o=bpy.context.object
            for v in o.data.vertices:
                t=(v.co.x+1)/2;v.co.y*=(.35+.65*math.sin(math.pi*min(1,.18+t*.72)))*.62;v.co.z*=.36
            q=Nn.to_track_quat('Z','Y').to_matrix().to_4x4();s=size*rng.uniform(.85,1.12)
            o.matrix_world=Matrix.Translation(P+Nn*size*.12)@q@Matrix.Rotation(rng.uniform(0,TAU),4,'Z')@Matrix.Diagonal((s,s,s,1));obs.append(o)
    o=join('gergelim',obs);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.clear()
    o.data.materials.append(mat_col('gergelim',.42,.2,color=lin('#F3DDAE')));return o
def bun_top():
    pr=catmull([(0,.70,1),(.3,.675,.97),(.62,.565,.86),(.88,.38,.62),(1.02,.19,.34),(1.03,.085,.12),(.985,.02,.02),(.93,0,-.1),(.5,.012,-1),(0,.015,-1)],7)
    pr=resample(pr,64)
    def f(x,y,z,r,a,h):
        k=max(0,h);d=.045*fbm(x,y,z,1.1,3,1)*smooth(-.1,.4,h)+.012*fbm(x,y,z,6,3,2)*k;l=math.hypot(r,z*.8)+1e-5
        w=1+.018*math.sin(a*2+1)+.012*math.sin(a*3);return (x*w+x/l*d,y*w+y/l*d,z+z/l*d)
    b=disc('pao_cima',pr,112,f,mat_bun());P=np.array(pr)
    def surf(p,a):
        z=np.interp(p*.8,P[:30,0],P[:30,1]);r=p*.8;e=.01;dz=(np.interp(r+e,P[:36,0],P[:36,1])-z)/e
        n=Vector((-dz*math.cos(a),-dz*math.sin(a),1)).normalized();q=f(r*math.cos(a),r*math.sin(a),z,r,a,.9);return Vector(q),n
    return b,sesame(surf,86)
def bun_bottom():
    pr=resample(catmull([(0,.265,-1),(.6,.268,-1),(.93,.262,-.9),(.985,.24,-.02),(1.02,.17,.16),(1.0,.07,.38),(.93,.012,.5),(.6,0,.6),(0,0,.6)],7),54)
    def f(x,y,z,r,a,h):
        d=.03*fbm(x,y,z,1.4,3,5)+(.016*fbm(x,y,z,9,3,6) if h<0 else 0);w=1+.015*math.sin(a*2+2);return (x*w*(1+d*.5),y*w*(1+d*.5),z+(d if z>.2 else 0))
    return disc('pao_base',pr,112,f,mat_bun())
def rough_disc(name,R,T,mat,seed,amp,edge,segs=140,n=56):
    pr=resample(catmull([(0,T,1),(R*.5,T,1),(R*.86,T*.98,.9),(R*.985,T*.78,.7),(R*1.01,T*.45,.5),(R*.97,T*.12,.2),(R*.84,0,0),(R*.4,0,0),(0,0,0)],6),n)
    def f(x,y,z,r,a,h):
        k=smooth(.3,1,r/R);d=edge*fbm(x,y,z*1.5,2.6,4,seed)*k+amp*fbm(x,y,z,6,4,seed+1);l=r+1e-5;up=1 if z>T*.5 else -.6
        return (x+x/l*d*k,y+y/l*d*k,z+up*(amp*1.1*fbm(x,y,z,5,4,seed+3)-.02*smooth(.55,1,r/R)))
    return disc(name,pr,segs,f,mat)
def patty():return rough_disc('carne',1.03,.27,mat_patty(),11,.05,.16)
def chicken():return rough_disc('frango',1.05,.27,mat_chicken(),23,.075,.24,150,60)
def cheese(name,col,seed=0,half=.93,g=54):
    V=[];U=[];R0=.985
    for i in range(g+1):
        for j in range(g+1):
            u,v=i/g*2-1,j/g*2-1;q=.13;ax,ay=abs(u),abs(v);cx,cy=max(0,ax-(1-q)),max(0,ay-(1-q))
            if cx>0 and cy>0:
                k=q*max(cx,cy)/q/math.hypot(cx,cy);cx*=k;cy*=k;ax=1-q+cx;ay=1-q+cy
            x=math.copysign(ax,u)*half;y=math.copysign(ay,v)*half;s=math.hypot(x,y);a=math.atan2(y,x);rr=R0+.02*fbm(math.cos(a),math.sin(a),0,2,3,seed)
            if s<=rr:p=(x,y,.012*fbm(x,y,0,3,3,seed+2))
            else:
                e=s-rr;rb=.045;arc=rb*math.pi/2
                if e<arc:t=e/rb;p=((rr+rb*math.sin(t))*math.cos(a),(rr+rb*math.sin(t))*math.sin(a),-rb*(1-math.cos(t)))
                else:
                    d=(e-arc)*(1.12+.5*fbm(math.cos(a)*2,math.sin(a)*2,1,2,3,seed+4));o=rr+rb+.018*math.sin(d*9)+.02*fbm(x*3,y*3,0,2,2,seed);p=(o*math.cos(a),o*math.sin(a),-rb-d)
            V.append(p);U.append((i/g,j/g))
    F=[(i*(g+1)+j,(i+1)*(g+1)+j,(i+1)*(g+1)+j+1,i*(g+1)+j+1) for i in range(g) for j in range(g)]
    o=mesh(name,V,F,U,None,mat_col(name,.3,.35,.25,(1,.5,.15),color=lin(col)));mod(o,'SOLIDIFY',thickness=.05,offset=1);mod(o,'BEVEL',width=.016,segments=2,limit_method='ANGLE');return o
def lettuce(name='alface',seed=0):
    rs,sg=20,220;V=[];C=[];pal=lin('#E2E89A');mid=lin('#8DB83A');deep=lin('#3F7F1B')
    for i in range(rs+1):
        t=i/rs
        for j in range(sg):
            a=TAU*j/sg;e=1.2+.13*noise.noise(Vector((math.cos(a)*1.4+seed,math.sin(a)*1.4,3)));r=.15+(e-.15)*t;k=max(0,(t-.42)/.58)**1.5
            n1=noise.noise(Vector((math.cos(a)*3.1+seed,math.sin(a)*3.1,1)));n2=noise.noise(Vector((math.cos(a)*7,math.sin(a)*7+seed,5)))
            z=k*(.115*math.sin(a*12+3*n1)+.045*math.sin(a*27+4*n2+2)+.014*math.sin(a*49+3*n1))-.15*max(0,t-.72)**1.2*2+.015*fbm(math.cos(a)*r,math.sin(a)*r,0,5,3,seed)
            rr=r+k*(.05*math.sin(a*21+3*n2)+.03*math.sin(a*47));V.append((rr*math.cos(a),rr*math.sin(a),z+.06))
            v=abs(math.sin(a*6.5+2*n1));c=mix(pal,mid,smooth(.25,.72,t));c=mix(c,deep,smooth(.7,1,t)*(.6+.4*n2));c=mix(pal,c,min(1,.35+v*1.6) if t<.85 else 1);C.append(c)
    F=[(i*sg+j,(i+1)*sg+j,(i+1)*sg+(j+1)%sg,i*sg+(j+1)%sg) for i in range(rs) for j in range(sg)]
    o=mesh(name,V,F,None,C,mat_col(name,.38,.25,.1,(.4,1,.2)));mod(o,'SOLIDIFY',thickness=.014,offset=0);return o
def slab(name,R,T,mat,x=0,y=0,z=0,tilt=(0,0),segs=64,wav=0):
    pr=[(0,T,1),(R*.5,T,1),(R*.93,T,1),(R*.985,T*.86,1),(R,T*.5,1),(R*.985,T*.14,1),(R*.93,0,1),(R*.5,0,1),(0,0,1)]
    def f(px,py,pz,r,a,h):
        k=1+.02*math.sin(a*3+x*5)+(wav*math.sin(a*26) if r>R*.9 else 0);return (px*k,py*k,pz+.008*math.sin(px*7+py*5))
    o=disc(name,pr,segs,f,mat);l=o.data.uv_layers[0].data
    for lp in o.data.loops:
        v=o.data.vertices[lp.vertex_index].co;l[lp.index].uv=(.5+v.x/R*.485,.5+v.y/R*.485)
    o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(tilt[0],4,'X')@Matrix.Rotation(tilt[1],4,'Y')@Matrix.Rotation(x*9+y*4,4,'Z');return o
def applyall(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
def tomato():
    m=mat_img('tomate',tex_tomato(),.22,.15,.5,.25);A=[]
    for i,(x,y) in enumerate(((.34,-.36),(-.40,-.22),(.04,.42))):A.append(slab('t%d'%i,.66,.085,m,x,y,.02+i*.035,(.05*(-1)**i,.045*(i-1))))
    return applyall(join('tomate',A))
def pickles():
    m=mat_img('picles',tex_pickle(),.25,.2,.5,.3);A=[]
    for i,(x,y) in enumerate(((.02,-.68),(.62,-.38),(-.6,-.42),(.5,.42),(-.45,.45),(.02,-.02))):A.append(slab('p%d'%i,.34,.055,m,x,y,.012*(i%3),(.12*math.sin(i*2),.1*math.cos(i*3)),52,.022))
    return applyall(join('picles',A))
def onion():
    rng=random.Random(5);A=[];m=mat_col('cebola',.24,.3,.4,(1,.5,.8))
    for i,(R,x,y) in enumerate(((.86,.02,-.05),(.7,.12,-.14),(.62,-.28,-.2),(.5,.38,-.3),(.42,-.3,.28),(.33,.1,-.45),(.3,.45,.3),(.2,-.45,-.38))):
        sg=72;V=[];C=[];F=[];cs=10;ph=rng.uniform(0,6);W=.036;Hh=.05
        for j in range(sg):
            a=TAU*j/sg;rr=R*(1+.05*math.sin(a*2+ph)+.02*math.sin(a*5+ph));z0=.03+.045*math.sin(a*2+ph*2)+(i%3)*.022
            for k in range(cs):
                b=TAU*k/cs;c,s=math.cos(b),math.sin(b);r2=rr+W*math.copysign(abs(c)**.6,c);V.append((x+r2*math.cos(a),y+r2*math.sin(a),z0+Hh*math.copysign(abs(s)**.6,s)))
                o=smooth(.35,.95,c);C.append(mix(mix(lin('#F6E7F0'),lin('#E3B3D2'),smooth(-.2,.6,c)),lin('#8E2A6B'),o))
        for j in range(sg):
            for k in range(cs):F.append((j*cs+k,((j+1)%sg)*cs+k,((j+1)%sg)*cs+(k+1)%cs,j*cs+(k+1)%cs))
        A.append(mesh('c%d'%i,V,F,None,C,m))
    return join('cebola',A)
def bacon(name='bacon',seed=1):
    m=mat_img('bacon',tex_bacon(),.3,.1,.45,.5);A=[]
    for s,(oy,rot,sx) in enumerate(((-.5,.14,.05),(.02,-.1,-.06),(.52,.09,.04))):
        nx,ny=90,14;bd=math.sqrt(1.05-oy*oy);Lx,W=2*bd+.34,.46;V=[];U=[]
        for i in range(nx+1):
            for j in range(ny+1):
                u,v=i/nx,j/ny;x=(u-.5)*Lx;y=(v-.5)*W*(1+.12*math.sin(u*17+s));e=.6*smooth(bd-.1,bd+.12,abs(x));k=.035+.04*e
                z=k*math.sin(u*31+s*2+v*1.4)+.03*math.sin(u*57+v*5+s)*(.4+abs(v-.5))-1.5*max(0,abs(x)-bd+.05)**1.35+.035*(abs(v-.5)*2)**2*math.sin(u*22+s)
                V.append((x+sx,y+oy+.05*math.sin(u*7+s*3),z+.05+.012*s));U.append((u*1.0,v))
        F=[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]
        o=mesh('b%d'%s,V,F,U,None,m);mod(o,'SOLIDIFY',thickness=.034,offset=0);o.rotation_euler.z=rot;A.append(o)
    return applyall(join(name,A))
def strands(name,cols,count,R,rad,seed,zr=.1,L=(.35,.8)):
    rng=random.Random(seed);A=[];m=mat_col(name,.2,.3,.6)
    V=[];F=[];C=[]
    for q in range(count):
        a=rng.uniform(0,TAU);d=R*math.sqrt(rng.random());x,y=d*math.cos(a),d*math.sin(a);h=rng.uniform(0,TAU);z=rng.uniform(.02,zr);l=rng.uniform(*L);n=9;cs=6;b0=len(V);c0=lin(rng.choice(cols));cv=rng.uniform(-3,3)
        for i in range(n):
            t=i/(n-1);h2=h+cv*(t-.5);x+=math.cos(h2)*l/n;y+=math.sin(h2)*l/n;d=math.hypot(x,y)
            if d>.86:k=(.86+.13*math.tanh((d-.86)/.13))/d;x*=k;y*=k;d*=k
            zz=z*(1-.45*smooth(.8,1,d))+.022*math.sin(t*5+q)-.05*smooth(.9,1,d);w=rad*(.62+.38*math.sin(math.pi*min(1,max(0,.08+.84*t))))
            for k in range(cs):
                b=TAU*k/cs;V.append((x-math.sin(h2)*w*1.5*math.cos(b),y+math.cos(h2)*w*1.5*math.cos(b),zz+w*.7*math.sin(b)));C.append(mix(c0,(1,.75,.4),.12*(1+math.sin(b))))
        for i in range(n-1):
            for k in range(cs):F.append((b0+i*cs+k,b0+(i+1)*cs+k,b0+(i+1)*cs+(k+1)%cs,b0+i*cs+(k+1)%cs))
        F.append(tuple(b0+k for k in range(cs)));F.append(tuple(b0+(n-1)*cs+k for k in reversed(range(cs))))
    return mesh(name,V,F,None,C,m)
def caramel():return strands('cebola_car',['#A85A1A','#C67A2A','#8A4412','#B96C22','#D8923C'],180,.84,.043,7,.12,(.34,.66))
def sauce(name,col,seed,R=.93,T=.075,drip=.16,rough=.2,wid=1):
    rng=random.Random(seed);D=[(rng.uniform(0,TAU),rng.uniform(.5,1),wid*rng.uniform(.07,.13)) for _ in range(9)]
    pr=resample(catmull([(0,T*.8,1),(R*.5,T*.85,1),(R*.85,T,1),(R*.97,T*.8,1),(R*1.0,T*.4,1),(R*.95,.0,1),(R*.7,0,1),(0,0,1)],6),34)
    def f(x,y,z,r,a,h):
        g=sum(s*math.exp(-(((a-c+math.pi)%TAU-math.pi)/w)**2) for c,s,w in D);k=smooth(.72,1,r/R);rr=r*(1+k*(.05*fbm(math.cos(a)*2,math.sin(a)*2,0,1.5,3,seed)+.13*min(1,g)))
        return (rr*math.cos(a),rr*math.sin(a),z-k*k*drip*1.35*g/(1+.35*g)-.02*k+.018*fbm(x,y,0,4,3,seed+1))
    return disc(name,pr,150,f,mat_col(name,rough,.4,.35,color=lin(col)))
def fry(seed,L=1.0,w=.085):
    rng=random.Random(seed);n=30;V=[];C=[];F=[];cs=12;bend=rng.uniform(-.12,.12)
    for i in range(n+1):
        t=i/n;x=(t-.5)*L;zz=.018*(1 if (i//1)%4<2 else -1)*1.0;s=1 if 0<i<n else .82
        for k in range(cs):
            b=TAU*k/cs;c,q=math.cos(b),math.sin(b);y=w*s*math.copysign(abs(c)**.45,c);z=w*.8*s*math.copysign(abs(q)**.45,q)+.02*math.sin(i*TAU/4)*(1 if q>0 else 1)+bend*(t-.5)**2*2
            V.append((x,y,z));e=smooth(.6,.98,max(abs(c),abs(q))**2);g=noise.noise(Vector((x*5+seed,y*9,z*9)));C.append(mix(lin('#F3C55C'),lin('#C9791E'),max(0,min(1,.35*e+.35*g+.15*math.sin(i*TAU/4)+(.4 if i in(0,n) else 0)))))
    for i in range(n):
        for k in range(cs):F.append((i*cs+k,(i+1)*cs+k,(i+1)*cs+(k+1)%cs,i*cs+(k+1)%cs))
    F.append(tuple(reversed(range(cs))));F.append(tuple(n*cs+k for k in range(cs)))
    m=bpy.data.materials.get('batata') or mat_col('batata',.45,.25,.1);return mesh('batata',V,F,None,C,m)
def crumbs(name,count,place,seed=3,cols=('#8E2A16','#6A1C0D','#C06A3A','#A93A1E'),size=(.03,.075)):
    rng=random.Random(seed);V=[];F=[];C=[];phi=(1+5**.5)/2
    I=[Vector(p).normalized() for p in ((-1,phi,0),(1,phi,0),(-1,-phi,0),(1,-phi,0),(0,-1,phi),(0,1,phi),(0,-1,-phi),(0,1,-phi),(phi,0,-1),(phi,0,1),(-phi,0,-1),(-phi,0,1))]
    T=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for q in range(count):
        P=Vector(place(rng));s=rng.uniform(*size);b=len(V);c=lin(rng.choice(cols));R=Matrix.Rotation(rng.uniform(0,6),3,'Z')@Matrix.Rotation(rng.uniform(0,6),3,'X')
        for v in I:V.append(P+R@Vector((v.x*s*rng.uniform(.7,1.3),v.y*s*rng.uniform(.6,1),v.z*s*rng.uniform(.5,.9))));C.append(mix(c,(.8,.45,.25),rng.uniform(0,.25)))
        F+=[(b+i,b+j,b+k) for i,j,k in T]
    return mesh(name,V,F,None,C,bpy.data.materials.get('farofa') or mat_col('farofa',.5,.05,.15),smooth_=False)
def plate():
    pr=resample(catmull([(0,.09,1),(1.6,.09,1),(1.95,.12,1),(2.35,.27,1),(2.52,.33,1),(2.56,.31,1),(2.3,.17,1),(1.7,.0,1),(1.5,0,1),(0,.02,1)],6),48);return disc('louca',pr,96,None,mat_col('louca',.18,0,.6,color=lin('#EFE6D6')))
def pool():
    R=2.02;pr=resample([(0,.2,1),(1.2,.2,1),(1.8,.2,1),(1.97,.185,1),(R,.15,1),(R*.99,.1,1),(0,.1,1)],40)
    def f(x,y,z,r,a,h):
        k=smooth(.6,1,r/R);rr=r*(1+k*.09*fbm(math.cos(a)*1.6,math.sin(a)*1.6,0,1.4,3,8));e=math.exp(-((r-1.12)/.14)**2)*.07;return (rr*math.cos(a),rr*math.sin(a),z+(.045*fbm(x,y,0,1.6,3,9)+e if z>.16 else 0))
    return disc('piscina',pr,130,f,mat_col('piscina',.16,.4,.5,(1,.5,.15),color=lin('#F59A17')))
