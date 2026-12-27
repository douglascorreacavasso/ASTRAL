"""ASTRAL visual assets: original crescent-and-ring mark, authored offline Blender geometry.
No user charts or personal information. Run Blender --background --python script -- output_dir palette.json.
"""
import bpy,sys,math,random,json
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);palette=json.loads(Path(args[1]).read_text())
out.mkdir(parents=True,exist_ok=True)
def rgb(s):
    v=[int(s[i:i+2],16)/255 for i in (1,3,5)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in v)
def mat(name,color,metal=0,rough=.35,emit=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb(color),1);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*rgb(color),1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough
    if emit:n.inputs['Emission Color'].default_value=(*rgb(color),1);n.inputs['Emission Strength'].default_value=emit
    return m
def clear():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.use_denoising=True
    s.render.threads_mode='FIXED';s.render.threads=2
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    s.render.resolution_percentage=100;s.world.color=(.09,.09,.09)
    s.view_settings.view_transform='AgX'
    return s
def camera(s,scale):
    bpy.ops.object.camera_add(location=(0,0,8));o=bpy.context.object;o.rotation_euler=(0,0,0);o.data.type='ORTHO';o.data.ortho_scale=scale;s.camera=o
def area(name,loc,color,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.size=size;o.data.color=color;o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
def ring(radius,thick,m,location=(0,0,0),rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=128,minor_segments=12,location=location,rotation=rotation,major_radius=radius,minor_radius=thick)
    o=bpy.context.object;o.data.materials.append(m);return o
def polygon(name,points,m,z=.05,extrude=.018,bevel=.014):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.resolution_u=12;c.fill_mode='BOTH';c.extrude=extrude;c.bevel_depth=bevel;c.bevel_resolution=3
    sp=c.splines.new('POLY');sp.points.add(len(points)-1)
    for p,(x,y) in zip(sp.points,points):p.co=(x,y,0,1)
    sp.use_cyclic_u=True;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location.z=z;o.data.materials.append(m);return o
def disk(x,y,z,r,m):
    return polygon('star',[(x+r*cos(i*2*pi/16),y+r*sin(i*2*pi/16)) for i in range(16)],m,z,0,0)
def sparkle(x,y,z,r,m):
    return polygon('spark',[(x+(r if i%2==0 else r*.23)*cos(i*pi/4),y+(r if i%2==0 else r*.23)*sin(i*pi/4)) for i in range(8)],m,z,0,0)
def plane(m,size=20,z=-.3):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z));bpy.context.object.data.materials.append(m)
def render(s,name,w,h):
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(out/name);bpy.ops.render.render(write_still=True)
# Icon, with the same original crescent enclosed in a gold circle.
s=clear();camera(s,2.5);s.render.film_transparent=False
gold=mat('CIS ouro',palette['ouro'][0],.72,.25,.12);pale=mat('CIS ouro luz',palette['ouro'][3],.23,.32,.6)
navy=mat('midnight','#10152d',.15,.32,.25);plane(navy)
ring(.91,.019,gold);ring(.85,.007,pale)
# Crescent defined by intersection of two circles, preserving left-bottom silhouette.
R=.60;r=.53;dx=.29;dy=.29;d=math.hypot(dx,dy);theta=math.atan2(dy,dx)
alpha=math.acos((R*R+d*d-r*r)/(2*d*R))
a1=theta+alpha;a2=theta-alpha+2*pi
outer=[(R*cos(a1+(a2-a1)*i/100),R*sin(a1+(a2-a1)*i/100)) for i in range(101)]
p0,p1=outer[-1],outer[0]
b0=math.atan2(p0[1]-dy,p0[0]-dx);b1=math.atan2(p1[1]-dy,p1[0]-dx)
# take inner arc through left/bottom edge, from outer lower intersection to upper
while b1>b0:b1-=2*pi
inner=[(dx+r*cos(b0+(b1-b0)*i/100),dy+r*sin(b0+(b1-b0)*i/100)) for i in range(1,100)]
polygon('Crescente dourado',outer+inner,gold,.10,.035,.02)
sparkle(.41,.40,.12,.11,pale);sparkle(-.58,.53,.12,.035,pale);sparkle(.58,-.47,.12,.035,pale)
area('Luz dourada',(-3,3,5),(1,.81,.5),800,4);area('Luz fria',(2,-2,4),(.38,.55,1),580,3)
render(s,'astral-brand-render.png',512,512)
# Static cinematic night sky, usable across screens; low contrast behind controls.
s=clear();s.cycles.samples=12;camera(s,12.8);plane(mat('night','#0b1429',0,.8,.45),40,-1)
gold=mat('ouro velho',palette['ouro'][1],.63,.4,.13);teal=mat('oceano',palette['oceano'][2],.2,.5,.42);star=mat('estrelas',palette['ouro'][3],0,.7,.36)
rng=random.Random(56001)
for i in range(230):
    x=rng.uniform(-6.35,6.35);y=rng.uniform(-3.55,3.55);r=rng.uniform(.004,.017)
    disk(x,y,-.4,r,star)
for x,y in [(-5,2.8),(5.8,2.6),(-5.4,-2.9),(4.8,-2.6)]:sparkle(x,y,-.32,.06,star)
for rad,tilt,axis in [(2.28,.0,0),(2.10,.67,.3),(2.10,-.67,-.3),(1.75,1.03,.7),(1.53,.0,0)]:
    ring(rad,.013,gold,(3.1,.55,-.1),(tilt,axis,.35))
ring(2.45,.009,teal,(3.1,.55,-.28),(0,0,0))
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.44,location=(3.1,.55,0));o=bpy.context.object;o.data.materials.append(mat('azul profundo',palette['oceano'][3],.55,.3,.08))
area('Luz quente',(-3,3,6),(1,.7,.38),270,5);area('Luz fria',(3,-2,4),(.35,.60,1),500,5)
render(s,'astral-night-render.png',1440,810)
