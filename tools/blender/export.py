"""Assa as texturas procedurais e exporta os GLB."""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S;which=sys.argv[-1];s=S.reset();from extras import *
def bake(ob,size,nsize):
    m=ob.data.materials[0];t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');im={}
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    for k,z in (('cor',size),('nor',nsize)):
        i=bpy.data.images.new(ob.name+'_'+k,z,z);i.colorspace_settings.name='sRGB' if k=='cor' else 'Non-Color';n=t.nodes.new('ShaderNodeTexImage');n.image=i;t.nodes.active=n;n.select=True
        if k=='cor':
            e=t.nodes.new('ShaderNodeEmission');t.links.new(b.inputs['Base Color'].links[0].from_socket,e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);s.cycles.samples=4;bpy.ops.object.bake(type='EMIT',margin=8);t.links.new(b.outputs[0],o.inputs[0])
        else:s.cycles.samples=8;bpy.ops.object.bake(type='NORMAL',margin=8)
        i.pack();im[k]=i
    q=N(m.name+'_web');a=q.n('TexImage');a.image=im['cor'];c=q.n('TexImage');c.image=im['nor'];nm=q.n('NormalMap');q.l(c.outputs[0],nm.inputs['Color']);q.set(color=a.outputs[0],rough=.5,normal=nm.outputs[0]);ob.data.materials[0]=q.m
def simple():
    for m in bpy.data.materials:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not b:continue
        for k in ('Normal','Roughness'):
            i=b.inputs[k]
            if i.links and i.links[0].from_node.type!='NORMAL_MAP':m.node_tree.links.remove(i.links[0])
        b.inputs['Transmission Weight'].default_value=0
def out(name):
    simple();bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,name+'.glb'),export_format='GLB',export_apply=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_image_format='AUTO',export_attributes=False,export_materials='EXPORT')
    print('GLB',name,os.path.getsize(os.path.join(OUT,name+'.glb'))//1024,'KB')
if which=='comida':
    a,g=bun_top();bake(a,1024,512);g.parent=a
    for o,z,n in ((bun_bottom(),1024,512),(patty(),1024,1024),(chicken(),1024,1024)):bake(o,z,n)
    cheese('cheddar','#F59A17',1);cheese('prato','#F7CF63',4);lettuce();tomato();pickles();onion();bacon();caramel();sauce('maionese','#FBF0D8',3,.9,.07,.05);sauce('molho','#EFA878',9);sauce('barbecue','#4A150A',14,.95,.06,.26,.12)
    for i in range(3):fry(i+1,(.95,.8,1.05)[i]).name='batata%d'%i
    def pl(r):
        a=r.uniform(0,TAU);d=r.uniform(1.12,1.7);return (d*math.cos(a),d*math.sin(a),.235)
    crumbs('farofa',150,pl);plate();pool()
elif which=='doces':cone();shake()
else:moto()
out(which)
