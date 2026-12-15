"""S05 'Lux field' (11 s, 330 f). A 3D bar field where bar height/colour = designed lux level per zone
(values shown in the deck: 12-27 lx, 55-80 lx, 200 lx at the entrance). Illustrative visualisation, not measured data."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
random.seed(7)

N = 330
a = parse(N); sc = reset(); world(top=(0.005, 0.008, 0.02), bottom=(0.001, 0.001, 0.003))
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); fl = bpy.context.object; fl.data.materials.append(mat_principled('floor', (0.01, 0.012, 0.018), 0.1))
COLS, ROWS = 26, 12
def lux(ix, iy):
    x = ix / (COLS - 1); y = iy / (ROWS - 1)
    base = 19 + 8 * math.sin(x * 9 + y * 2)                        # 12-27 lx general
    wall = 67 + 12 * math.sin(x * 14)                                # 55-80 lx wall zones
    zone = 1.0 if y > 0.6 else 0.0
    ent = 200 * math.exp(-(((x - 0.5) / 0.07) ** 2 + ((y - 0.15) / 0.22) ** 2))   # 200 lx entrance peak
    return max(10, lerp(base, wall, zone * ease((y - 0.6) / 0.25)) + ent)
bars = []
for ix in range(COLS):
    for iy in range(ROWS):
        v = lux(ix, iy); h = 0.05 + v / 200.0 * 3.2; col = lerp3((1.0, 0.45, 0.12), (1.0, 0.88, 0.55), min(1, v / 200.0) ** 0.6)
        bpy.ops.mesh.primitive_cube_add(size=1, location=((ix - COLS/2) * 0.55, (iy - ROWS/2) * 0.55, 0)); b = bpy.context.object
        b.scale = (0.44, 0.44, h); b.data.materials.append(mat_emit('b', col, 0.25 + v / 400.0)); bars.append((b, h, ix, iy))
def drive(f):
    for b, h, ix, iy in bars:
        t = ease((f - 20 - ix * 3.2 - iy * 1.1) / 45.0); b.scale.z = max(0.001, h * t); b.location.z = b.scale.z / 2
add_motion_handler(drive)
area_light((0, -6, 8), (30, 0, 0), 10.0, 180, (1, 0.9, 0.8))
volume_haze((26, 18, 8), (0, 0, 2), 0.003, 0.3)
tgt = empty((0, 0, 0.6)); cam = camera(35, dof_target=tgt, fstop=4.5); look_at(cam, tgt)
for f in range(1, N + 1, 6):
    u = ease(f / N); cam.location = (lerp(-14, 4, u), lerp(-20, -12, u), lerp(13.0, 4.5, u)); cam.keyframe_insert('location', frame=f)
setup_render(a, N, a.fps); render(a, N)
