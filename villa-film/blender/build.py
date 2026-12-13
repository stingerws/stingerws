# Blender 5.x (bpy) path-traced scene of the Jellyfish-lit villa facade.
# usage: python build.py out.blend   |  render: python render.py in.blend out.png [w h samples]
import bpy, bmesh, math, sys, random
from mathutils import Vector
random.seed(3)
S=0.0455
X=lambda p:(p-500)*S
Y=lambda p:(277-p)*S
def fr(a,b,t,bt): return dict(x0=X(a),x1=X(b),y1=Y(t),y0=Y(bt))
def fa(a,b,apex,bt): return dict(arch=True,x0=X(a),x1=X(b),yTop=Y(apex),y0=Y(bt))
HO=dict(
 archL=[fa(66,82,65,90),fa(108,124,65,90)], archR=[fa(849,865,65,90),fa(889,905,65,90),fa(930,946,65,90)],
 jaliL=fr(70,120,130,188), doorL=fr(62,135,205,270), narrowL=fr(192,210,128,190), winL=fr(182,230,205,270),
 bayU=[fr(297,350,130,190),fr(372,425,130,190),fr(447,500,130,190),fr(522,575,130,190)],
 bayL=[fr(297,345,205,270),fa(380,428,195,268),fr(447,497,205,270),fr(522,572,205,270)],
 lowV=fa(600,632,207,268), jaliR=fr(650,695,130,190), winR=fr(650,697,205,270),
 narrowR=fr(778,800,130,190), winR2=fr(765,810,205,270), winR3=fr(875,940,205,270))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,color,rough=0.6,metal=0,emit=None,es=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
def noise_bump(m,scale,strength):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=12
    bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=strength
    nt.links.new(t.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs['Normal'],b.inputs['Normal'])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['Factor'].default_value=0.5
    mx.inputs[6].default_value=(*b.inputs['Base Color'].default_value[:3],1); mx.inputs[7].default_value=(0.72,0.68,0.6,1)
    nt.links.new(t.outputs['Fac'],mx.inputs['Factor']); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
plaster=mat('plaster',(0.78,0.73,0.64),0.85); noise_bump(plaster,60,0.15)
stone=mat('stone',(0.42,0.38,0.33),0.55); noise_bump(stone,25,0.25)
roofm=mat('roof',(0.5,0.47,0.42),0.9)
glass=mat('glass',(0.02,0.03,0.04),0.05,0.0)
glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=0.0
ground=mat('ground',(0.16,0.15,0.14),0.35); noise_bump(ground,8,0.05)
grass=mat('grass',(0.03,0.07,0.02),0.9)
WARM=(1.0,0.62,0.28)
warmem=mat('warmem',WARM,1,0,WARM,6)
jalim=mat('jali',(0.08,0.05,0.03),0.4,0.8)

def link(o): bpy.context.collection.objects.link(o); return o
def box(x0,x1,y0,y1,z0,z1,m):
    # three coords (x,y up,z front) -> blender (x,-z,y)
    me=bpy.data.meshes.new('b'); o=bpy.data.objects.new('b',me); link(o)
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.to_mesh(me); bm.free()
    o.scale=(x1-x0,z1-z0,y1-y0); o.location=((x0+x1)/2,-(z0+z1)/2,(y0+y1)/2); o.data.materials.append(m); return o
def cutter(h,z0,z1):
    objs=[]
    if h.get('arch'):
        r=(h.x1-h.x0)/2 if False else (h['x1']-h['x0'])/2; ys=h['yTop']-r
        objs.append(box(h['x0'],h['x1'],h['y0'],ys,z0,z1,stone))
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=z1-z0,location=((h['x0']+h['x1'])/2,-(z0+z1)/2,ys),rotation=(math.pi/2,0,0)); objs.append(bpy.context.object)
    else: objs.append(box(h['x0'],h['x1'],h['y0'],h['y1'],z0,z1,stone))
    return objs
def bool_cut(target,cutters):
    for c in cutters:
        md=target.modifiers.new('c','BOOLEAN'); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'
        bpy.context.view_layer.objects.active=target; bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(c,do_unlink=True)
def layer(x0,x1,ytop,zfront,depth,holes,m=plaster):
    o=box(x0,x1,0,ytop,zfront-depth,zfront,m)
    cs=[]
    for h in holes: cs+=cutter(h,zfront-depth-0.1,zfront+0.1)
    bool_cut(o,cs); return o
glaze_all=[HO['doorL'],HO['winL'],HO['bayL'][0],HO['bayL'][2],HO['bayL'][3],HO['winR'],HO['winR2'],HO['winR3']]
baseHoles=[*HO['archL'],*HO['archR'],HO['jaliL'],HO['doorL'],HO['narrowL'],HO['winL'],*HO['bayU'],*HO['bayL'],HO['lowV'],HO['jaliR'],HO['winR'],HO['narrowR'],HO['winR2'],HO['winR3']]
# base wall (stepped parapet, simplified as three blocks sharing holes)
base=layer(X(22),X(975),Y(77),0,1.3,baseHoles)
layer(X(22),X(178),Y(57),0.6,1.9,[HO['archL'][0],HO['archL'][1],fr(45,150,97,277)])
layer(X(735),X(975),Y(55),0.6,1.9,[*HO['archR'],fa(760,822,88,277),fr(858,960,97,260)])
layer(X(287),X(585),Y(120),0.4,1.7,[*HO['bayU'],*HO['bayL']])
layer(X(588),X(640),Y(190),0.5,1.8,[HO['lowV']])
# body behind
box(X(22),X(975),0,Y(77),-12,-1.2,plaster)
# glowing interiors + jali screens
def interior(h,z=-1.0):
    if h.get('arch'):
        r=(h['x1']-h['x0'])/2; ys=h['yTop']-r
        box(h['x0'],h['x1'],h['y0'],ys,z-0.05,z,warmem)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=0.05,location=((h['x0']+h['x1'])/2,-(z-0.025),ys),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(warmem)
    else: box(h['x0'],h['x1'],h['y0'],h['y1'],z-0.05,z,warmem)
for h in baseHoles: interior(h)
# jali lattice: grid of thin metal bars in front of openings
def jali(h,lower=False,z=-0.4):
    x0,x1,y0,y1=h['x0'],h['x1'],h['y0'],(h['y0']+(h['y1']-h['y0'])*(0.5 if lower else 1)) if not h.get('arch') else h['y1'] if 'y1' in h else h['yTop']
    n=int((x1-x0)/0.16); k=int((y1-y0)/0.16)
    for i in range(n+1):
        x=x0+(x1-x0)*i/max(n,1); box(x-0.012,x+0.012,y0,y1,z-0.03,z+0.03,jalim)
    for j in range(k+1):
        y=y0+(y1-y0)*j/max(k,1); box(x0,x1,y-0.012,y+0.012,z-0.03,z+0.03,jalim)
for h in [HO['jaliL'],HO['jaliR'],*HO['bayU']]: jali(h)
# hoods + LED line
for h in [HO['jaliL'],HO['jaliR'],HO['narrowL'],HO['narrowR'],*HO['bayU']]:
    box(h['x0']-0.25,h['x1']+0.25,h['y1'],h['y1']+0.12,-0.1,0.55,stone)
    box(h['x0']-0.1,h['x1']+0.1,h['y1']-0.04,h['y1']-0.01,0.5,0.54,warmem)
# steps with LED edges
for a,b in [(335,440),(530,635),(66,134)]:
    x0,x1=X(a),X(b)
    for i in range(3):
        box(x0-(2-i)*0.25,x1+(2-i)*0.25,0,0.17*(3-i),-0.15,0.55+0.4*(3-i),stone)
        box(x0-(2-i)*0.25,x1+(2-i)*0.25,0.17*(3-i)-0.03,0.17*(3-i)-0.005,0.55+0.4*(3-i),0.56+0.4*(3-i),warmem)
# ground, lawn, road
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-0.001)); g=bpy.context.object; g.data.materials.append(grass)
box(-40,40,-0.002,0.01,0.6,10,ground)          # forecourt paving
box(-40,40,-0.002,0.005,10,16,mat('road',(0.05,0.05,0.055),0.5))
# uplights
ups=[38,170,200,291,357,433,438,512,583,614,647,700,752,830,845,968]
def spot(loc,rot,power,angle,blend,col=WARM):
    bpy.ops.object.light_add(type='SPOT',location=loc,rotation=rot); l=bpy.context.object
    l.data.energy=power; l.data.color=col; l.data.spot_size=angle; l.data.spot_blend=blend; l.data.shadow_soft_size=0.05; return l
for p in ups:
    wz=0.62 if (p<178 or p>735) else 0.42 if 287<=p<=585 else 0.52 if 588<=p<=640 else 0.02
    spot((X(p),-(wz+0.28),0.05),(0,0,0),260,math.radians(36),0.6)
    # point toward wall top: spot default aims -Z; rotate to aim +Z (up)
    bpy.context.object.rotation_euler=(math.radians(180),0,0)
# window spill: area light behind glazing
for h in glaze_all:
    bpy.ops.object.light_add(type='AREA',location=((h['x0']+h['x1'])/2,0.4,(h['y0']+h['y1'])/2),rotation=(math.radians(90),0,0)); l=bpy.context.object
    l.data.energy=250; l.data.color=WARM; l.data.size=(h['x1']-h['x0']); l.data.size_y=(h.get('y1',h.get('yTop'))-h['y0'])
# hood downlights
for h in [HO['jaliL'],HO['jaliR'],*HO['bayU']]:
    bpy.ops.object.light_add(type='AREA',location=((h['x0']+h['x1'])/2,-0.5,h['y1']-0.05),rotation=(0,0,0)); l=bpy.context.object
    l.data.energy=60; l.data.color=WARM; l.data.size=h['x1']-h['x0']; l.data.size_y=0.1
# palms (simple trunks + frond cards)
def palm(x,y):
    h=random.uniform(5,7)
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=0.22,radius2=0.12,depth=h,location=(x,y,h/2)); bpy.context.object.data.materials.append(mat('trunk',(0.25,0.18,0.12),0.9))
    for k in range(14):
        a=k/14*2*math.pi
        bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=0.18,radius2=0.0,depth=3.0,location=(x+math.cos(a)*1.2,y+math.sin(a)*1.2,h-0.3),rotation=(math.radians(110)*math.sin(a)*-1 if False else math.radians(70),0,a+math.pi/2))
        bpy.context.object.data.materials.append(mat('frond',(0.05,0.14,0.04),0.7))
for x in (-9,-4,4,9,14,-14): palm(x,-8-random.random()*2)
# world: blue hour sky
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; sky=w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type='MULTIPLE_SCATTERING'; sky.sun_elevation=math.radians(-4.0); sky.sun_rotation=math.radians(200); sky.air_density=1.0
w.node_tree.links.new(sky.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=0.8
# volumetric haze
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-12,6)); v=bpy.context.object; v.scale=(70,50,14)
vm=bpy.data.materials.new('vol'); vm.use_nodes=True; nt=vm.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type!='OUTPUT_MATERIAL']
sv=nt.nodes.new('ShaderNodeVolumeScatter'); sv.inputs['Density'].default_value=0.012; sv.inputs['Anisotropy'].default_value=0.4
nt.links.new(sv.outputs[0],nt.nodes['Material Output'].inputs['Volume']); v.data.materials.append(vm); v.display_type='WIRE'
# camera 24mm full frame
cam=bpy.data.cameras.new('c'); cam.lens=24; cam.sensor_width=36; co=bpy.data.objects.new('cam',cam); link(co); sc.camera=co
co.location=(-6,-26,5.0); d=Vector((X(500)-co.location.x, 0-co.location.y, 4.5-co.location.z)); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
