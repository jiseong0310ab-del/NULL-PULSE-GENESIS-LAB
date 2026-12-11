"""Headless Blender proof: original chrome ribbon, morph targets, real Cycles MatCap."""
import bpy, math, json, pathlib, hashlib
from mathutils import Vector
from math import sin, cos, pi
OUT=pathlib.Path(__file__).resolve().parent/'assets'
OUT.mkdir(exist_ok=True)
def reset():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.cycles.samples=96; s.cycles.use_denoising=False; s.cycles.adaptive_threshold=.025
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.render.resolution_percentage=100
    s.world=bpy.data.worlds.new('Black studio'); s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.11,.13,.16,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.35
    s.view_settings.view_transform='AgX'
    return s
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def panel(name,loc,power,size,sy,color):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='RECTANGLE'; d.size=size; d.size_y=sy; d.color=color
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc; aim(o,(0,0,0))
def camera(loc,scale):
    d=bpy.data.cameras.new('Editorial camera'); d.type='ORTHO'; d.ortho_scale=scale
    o=bpy.data.objects.new('Editorial camera',d); bpy.context.collection.objects.link(o); o.location=loc; aim(o,(0,0,0)); bpy.context.scene.camera=o
def metal():
    m=bpy.data.materials.new('POLISHED / CHROMIUM'); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(.65,.68,.72,1); p.inputs['Metallic'].default_value=1; p.inputs['Roughness'].default_value=.19
    return m
def studio():
    panel('long softbox',(-3,-4,5),1100,5,1.2,(1,.96,.89))
    panel('vertical strip',(4,-1,1),850,.7,5,(.78,.87,1))
    panel('rim',(-1,4,2),1400,4,.7,(1,1,1))
    panel('small low bounce',(0,-2,-4),450,2,1,(.8,.85,1))
def render(s,name,w,h,transparent=True):
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent; s.render.filepath=str(OUT/name)
    bpy.ops.render.render(write_still=True)
s=reset(); studio(); camera((4.7,-7.3,4.4),6.9)
# Closed, thick ribbon; two turns of material orientation avoid seam inversion.
N,M=128,16
def center(t):
    r=1.55+.26*cos(3*t+.35)+.13*sin(2*t)
    return Vector((r*cos(t)*1.32,r*sin(t)*.78,.56*sin(2*t+.2)+.16*cos(3*t)))
verts=[]
for i in range(N):
    t=2*pi*i/N; c=center(t); T=(center(t+.001)-center(t-.001)).normalized()
    a=T.cross(Vector((0,0,1))).normalized(); b=T.cross(a).normalized()
    angle=t+.43*sin(2*t); u=a*cos(angle)+b*sin(angle); v=-a*sin(angle)+b*cos(angle)
    width=.53+.18*cos(2*t-.4)+.08*sin(3*t); depth=.095+.025*cos(3*t)
    for j in range(M):
        q=2*pi*j/M; cs=cos(q); sn=sin(q)
        # softened rectangular section, not a tube
        verts.append(tuple(c+u*(width*math.copysign(abs(cs)**.42,cs))+v*(depth*math.copysign(abs(sn)**.42,sn))))
faces=[]
for i in range(N):
    for j in range(M):
        faces.append((i*M+j, i*M+(j+1)%M, ((i+1)%N)*M+(j+1)%M, ((i+1)%N)*M+j))
me=bpy.data.meshes.new('Folded band'); me.from_pydata(verts,[],faces); me.update()
o=bpy.data.objects.new('MONOLITH / folded chrome',me); bpy.context.collection.objects.link(o); o.data.materials.append(metal())
for p in me.polygons:p.use_smooth=True
bpy.context.view_layer.objects.active=o; o.select_set(True)
# Correct normals before export.
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
o.shape_key_add(name='Basis')
k=o.shape_key_add(name='compress')
q=o.shape_key_add(name='shear')
for i,(x,y,z) in enumerate(verts):
    k.data[i].co=(x*1.12,y*.70,z*.55)
    q.data[i].co=(x+.43*z,y+.20*sin(x*1.7),z+.23*x)
render(s,'monolith.png',960,640)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.gltf(filepath=str(OUT/'monolith.glb'),export_format='GLB',use_selection=True,export_morph=True)
# MatCap: actual shaded sphere from identical studio, orthographic camera aligned to front.
s=reset();studio();camera((0,-7,0),2.02)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1)
sphere=bpy.context.object;sphere.data.materials.append(metal())
for p in sphere.data.polygons:p.use_smooth=True
render(s,'matcap.png',512,512)
files={}
for name in ('monolith.png','monolith.glb','matcap.png'):
    b=(OUT/name).read_bytes(); files[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(OUT/'manifest.json').write_text(json.dumps({'blender':bpy.app.version_string,'renderer':'Cycles CPU','vertices':N*M,'quads':N*M,'morphs':['compress','shear'],'files':files},indent=2)+'\n')
print('FOUNDRY_OK',json.dumps(files))
