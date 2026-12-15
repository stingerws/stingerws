"""S01 'Darkness -> Spark' (6 s, 180 f @30). A bioluminescent jellyfish of light blooms in a black studio.
Camera: slow dolly-in with an 8 degree orbit. Brand motif: the Jellyfish logo as a living form of light."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
N = 180
a = parse(N); sc = reset(); world(top=(0.004, 0.007, 0.02), bottom=(0.001, 0.001, 0.002))
jf = jellyfish(loc=(0, 0, 1.6), scale=1.0, color=GOLD, strength=1.5)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -2.2)); fl = bpy.context.object
fl.data.materials.append(mat_principled('floor', (0.01, 0.012, 0.02), 0.18, 0.0))
area_light((0, 0, 4.0), (0, 0, 0), 3.0, 220, GOLD, 'DISK')
area_light((-4, -3, 1.5), (80, 0, -40), 4.0, 60, COOL)
volume_haze((24, 24, 12), (0, 0, 3.5), 0.0035, 0.45)
tgt = empty((0, 0, -0.5)); cam = camera(35, dof_target=tgt, fstop=2.0); look_at(cam, tgt)
# bloom of light: emission fades up over the first second
bell_m = jf['bell'].data.materials[0]
def drive(f):
    t = f / 30.0; jf['update'](t)
    k = ease((t - 0.2) / 2.0)
    for n in bell_m.node_tree.nodes:
        if n.type == 'MATH': n.inputs[1].default_value = 1.5 * k
    for o in jf['tentacles']: o.data.materials[0].node_tree.nodes['Emission'].inputs['Strength'].default_value = 2.6 * k
add_motion_handler(drive)
ang0, ang1 = math.radians(-8), math.radians(8)
for f in range(1, N + 1, 6):
    u = ease(f / N); r = lerp(13.5, 10.0, u); th = lerp(ang0, ang1, u)
    cam.location = (math.sin(th) * r, -math.cos(th) * r, lerp(1.9, 1.6, u)); cam.keyframe_insert('location', frame=f)
setup_render(a, N, a.fps); render(a, N)
