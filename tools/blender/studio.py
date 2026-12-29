"""Luz, câmera e render de conferência."""
import bpy, math
from mathutils import Vector
def gpu():
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='HIP';p.get_devices()
    for d in p.devices:d.use=(d.type=='HIP')
    bpy.context.scene.cycles.device='GPU'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';gpu();s.cycles.use_denoising=True
    s.world=bpy.data.worlds.new('w')
    return s
def area(loc,to,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.size=size;l.color=col;o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(loc,to,lens=60):
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o;return o
def bg(col,strength=.5):
    w=bpy.context.scene.world
    try:w.use_nodes=True
    except Exception:pass
    t=w.node_tree;t.nodes.clear();b=t.nodes.new('ShaderNodeBackground');o=t.nodes.new('ShaderNodeOutputWorld');b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=strength;t.links.new(b.outputs[0],o.inputs[0])
def shot(path,w=900,h=900,spp=48,transparent=False):
    s=bpy.context.scene;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=spp;s.render.film_transparent=transparent;s.render.filepath=path;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception:pass
    bpy.ops.render.render(write_still=True)

def bggrad(stops,strength=1):
    t=bpy.context.scene.world;t.use_nodes=True;t=t.node_tree;t.nodes.clear();n=lambda k:t.nodes.new('ShaderNode'+k)
    c,x,r,b,o=n('TexCoord'),n('SeparateXYZ'),n('ValToRGB'),n('Background'),n('OutputWorld');m=n('Math');m.operation='MULTIPLY_ADD';m.inputs[1].default_value=.5;m.inputs[2].default_value=.5
    e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for i,(p,k) in enumerate(stops):e[i].position=p;e[i].color=(*k,1)
    L=t.links.new;L(c.outputs['Generated'],x.inputs[0]);L(x.outputs[2],m.inputs[0]);L(m.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=strength;L(b.outputs[0],o.inputs[0])
