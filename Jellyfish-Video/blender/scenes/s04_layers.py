"""S04 'Layers of light' (12 s, 360 f). Five floating glass layers rise in order: ground uplights, wall wash, linear light, jali, entrance.
Camera orbits 70 degrees. Futuristic-UI feel: glass cards with glowing edges, thin gold hairlines."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
random.seed(7)

N = 360
a = parse(N); sc = reset(); world(top=(0.006, 0.009, 0.022), bottom=(0.001, 0.001, 0.003))
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -1.5)); fl = bpy.context.object; fl.data.materials.append(mat_principled('floor', (0.012, 0.014, 0.02), 0.12, 0.0))
glass = mat_glass('glass', (0.7, 0.8, 0.95), 0.05)
edge = mat_emit('edge', GOLD, 4.0)
def card(z, w=5.2, h=3.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z)); c = bpy.context.object; c.scale = (w, 0.06, h); c.data.materials.append(glass)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z - h/2)); e = bpy.context.object; e.scale = (w, 0.075, 0.03); e.data.materials.append(edge)
    e.parent = c; e.matrix_parent_inverse = c.matrix_world.inverted(); return c
def glow_box(x, y, z, sx, sy, sz, strength=6.0, col=WARM):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, sz); o.data.materials.append(mat_emit('g', col, strength)); return o
layers = []
names = ['uplight', 'wash', 'linear', 'jali', 'entrance']
for i, nm in enumerate(names):
    y = -i * 1.15; c = card(0.0); c.location = (0, y, 0.0); parts = [c] + list(c.children)
    if nm == 'uplight':
        for x in (-2.0, -0.7, 0.7, 2.0):
            parts += [glow_box(x, y - 0.1, -1.3, 0.16, 0.16, 0.06, 8.0)]
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.05, radius2=0.45, depth=2.3, location=(x, y - 0.1, -0.2)); co = bpy.context.object; co.data.materials.append(mat_emit('cone', WARM, 0.8)); parts.append(co)
    if nm == 'wash':
        for x in (-2.0, -0.7, 0.7, 2.0):
            bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y - 0.05, 0.0), rotation=(math.pi/2, 0, 0)); p = bpy.context.object; p.scale = (0.9, 2.4, 1); p.data.materials.append(mat_emit('w', WARM, 0.9)); parts.append(p)
    if nm == 'linear':
        for z in (-1.1, 0.0, 1.1): parts += [glow_box(0, y - 0.07, z, 4.4, 0.02, 0.035, 9.0, GOLD)]
    if nm == 'jali':
        for ix in range(-9, 10):
            for iz in range(-5, 6):
                if (ix + iz) % 2 == 0: parts += [glow_box(ix * 0.17, y - 0.06, iz * 0.17, 0.09, 0.02, 0.09, 6.0)]
    if nm == 'entrance':
        for s in range(4): parts += [glow_box(0, y - 0.1 - s * 0.12, -1.35 + s * 0.12, 3.2 - s * 0.35, 0.1, 0.03, 9.0, GOLD)]
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.65, depth=0.03, location=(0, y - 0.07, 0.35), rotation=(math.pi/2, 0, 0)); ar = bpy.context.object; ar.data.materials.append(mat_emit('arch', WARM, 3.0)); parts.append(ar)
    layers.append((parts, i))
def drive(f):
    for parts, i in layers:
        t = ease((f - 18 - i * 34) / 40.0)
        for p in parts:
            if p.parent is None or p.parent not in parts: pass
        parts[0].scale.z = max(0.001, 3.0 * t) if False else parts[0].scale.z
        for p in parts: p.hide_render = t <= 0.001; p.hide_viewport = t <= 0.001
        parts[0].location.z = (1 - t) * -1.2 + 0.0
        parts[0].location.x = 0
add_motion_handler(drive)
area_light((0, -6, 6), (50, 0, 0), 8.0, 260, (1, 0.95, 0.9)); area_light((6, -2, 3), (70, 0, 60), 4.0, 120, COOL)
volume_haze((24, 24, 10), (0, -2, 2), 0.004, 0.4)
tgt = empty((0, -2.3, 0.0)); cam = camera(35, dof_target=tgt, fstop=3.2); look_at(cam, tgt)
for f in range(1, N + 1, 6):
    u = ease(f / N); th = math.radians(lerp(-38, 32, u)); r = lerp(11.5, 9.0, u)
    cam.location = (math.sin(th) * r, -2.3 - math.cos(th) * r, lerp(1.2, 2.4, u)); cam.keyframe_insert('location', frame=f)
setup_render(a, N, a.fps); render(a, N)
