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
def glass(name,color,trans=.65,rough=.12):
    m=mat(name,color,0,rough,0)
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Transmission Weight'].default_value=trans
    n.inputs['IOR'].default_value=1.46
    n.inputs['Coat Weight'].default_value=.82
    n.inputs['Coat Roughness'].default_value=.07
    return m
def clear():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True
    s.render.threads_mode='FIXED';s.render.threads=1
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    s.render.resolution_percentage=100;s.world.color=(.11,.11,.11)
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

def line3(name,pts,z,material,r=.009,cyclic=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=12;c.bevel_depth=r;c.bevel_resolution=3
    sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for pt,(x,y) in zip(sp.points,pts):pt.co=(x,y,z,1)
    sp.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(material)
def amber(mode):
    m=glass('Vidro ambar iluminado','#ff9c10',.82 if mode=='A' else .76,.09);n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Emission Strength'].default_value=.20 if mode=='A' else .31
    n.inputs['Coat Weight'].default_value=.90
    tex=m.node_tree.nodes.new('ShaderNodeTexCoord'); sep=m.node_tree.nodes.new('ShaderNodeSeparateXYZ');ramp=m.node_tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.0;ramp.color_ramp.elements[0].color=(*rgb('#ff6705'),1)
    ramp.color_ramp.elements[1].position=1;ramp.color_ramp.elements[1].color=(*rgb('#ffc34b'),1)
    ramp.color_ramp.elements.new(.48).color=(*rgb('#ffad12'),1)
    links=m.node_tree.links;links.new(tex.outputs['Generated'],sep.inputs[0]);links.new(sep.outputs['Y'],ramp.inputs['Fac']);links.new(ramp.outputs[0],n.inputs['Base Color']);links.new(ramp.outputs[0],n.inputs['Emission Color'])
    return m
def strip(loc,color,power,w,h):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='RECTANGLE';o.data.size=w;o.data.size_y=h;o.data.color=color;o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
for mode in ('C',):
    s=clear();camera(s,2.5);s.render.film_transparent=False;s.view_settings.view_transform='Standard';s.view_settings.exposure=-.25;s.world.color=(.025,.025,.025)
    gold=mat('Ouro iluminado','#ffc246',.78,.18,.35);pale=mat('Reflexo quente','#fff3c4',.25,.14,.75)
    navy=mat('Noite profunda','#061225',0,.95,0);nodes=navy.node_tree.nodes;nodes.clear();em=nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*rgb('#071528'),1);em.inputs['Strength'].default_value=.85;outnode=nodes.new('ShaderNodeOutputMaterial');navy.node_tree.links.new(em.outputs[0],outnode.inputs['Surface']);plane(navy)
    ring(.93,.031,gold);ring(.86,.011,pale);ring(.96,.010,glass('Aro vidro','#ffdc74',.70,.10))
    R=.645;r=.50;dx=.295;dy=.285;d=math.hypot(dx,dy);theta=math.atan2(dy,dx);alpha=math.acos((R*R+d*d-r*r)/(2*d*R))
    a1=theta+alpha;a2=theta-alpha+2*pi
    outer=[(R*cos(a1+(a2-a1)*i/100),R*sin(a1+(a2-a1)*i/100)) for i in range(101)]
    p0,p1=outer[-1],outer[0];b0=math.atan2(p0[1]-dy,p0[0]-dx);b1=math.atan2(p1[1]-dy,p1[0]-dx)
    while b1>b0:b1-=2*pi
    inner=[(dx+r*cos(b0+(b1-b0)*i/100),dy+r*sin(b0+(b1-b0)*i/100)) for i in range(1,100)]
    outline=outer+inner
    polygon('Lua crescente vidro curvo',outline,amber(mode),.11,.086,.049)
    line3('Contorno luminoso dourado',outline,.13,gold,.013,True)
    # Physical curved strip reflection along the concave/convex crescent.
    reflection=[(.603*cos(a),.603*sin(a)) for a in [math.radians(146+i*.8) for i in range(88)]]
    line3('Reflexo curvo longo',reflection,.23,pale,.007)
    line3('Reflexo curto',[(.588*cos(math.radians(250+i*.9)),.588*sin(math.radians(250+i*.9))) for i in range(31)],.23,gold,.005)
    sparkle(.43,.41,.20,.126,pale);sparkle(-.59,.54,.18,.044,pale);sparkle(.59,-.48,.18,.044,pale)
    strip((-2.8,3.2,4.1),(1,.84,.48),1000,3.0,.55)
    strip((2.4,-1.3,3.4),(.50,.75,1),680,2.4,.48)
    area('Luz ambiente dourada',(.2,3.8,3.7),(1,.9,.68),380,2.7)
    render(s,'moon-'+mode+'.png',512,512)
