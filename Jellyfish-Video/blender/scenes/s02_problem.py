"""S02 'The problem' (9 s, 270 f). A flat plaster wall lit by scattered cool floodlights: glare, no depth, no hierarchy.
Deliberately unflattering - it is the 'before'. Camera slides laterally."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
random.seed(7)

N = 270
a = parse(N); sc = reset(); world(top=(0.006, 0.01, 0.03), bottom=(0.001, 0.001, 0.003))
plaster = mat_principled('plaster', (0.55, 0.53, 0.5), 0.9)
def box(x0, x1, y0, y1, z0, z1, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = bpy.context.object
    o.scale = (x1-x0, y1-y0, z1-z0); o.data.materials.append(m); return o
box(-14, 14, 0, 0.6, 0, 7, plaster)                                   # wall (front face at y=0)
for i, x in enumerate((-9, -4.5, 0, 4.5, 9)):                          # flat, dull windows
    box(x-1.0, x+1.0, -0.02, 0.05, 1.2, 3.4, mat_principled('win%d'%i, (0.02, 0.03, 0.04), 0.1))
    box(x-1.0, x+1.0, -0.02, 0.05, 4.4, 6.0, mat_principled('winu%d'%i, (0.02, 0.03, 0.04), 0.1))
box(-30, 30, -20, 0, -0.3, 0, mat_principled('ground', (0.05, 0.05, 0.055), 0.6))
# scattered harsh floodlights (the problem)
FL = [(-11, -6, 0.4, 5.5), (-3.5, -7, 0.3, 5.0), (3, -5, 0.4, 6.0), (10.5, -7.5, 0.3, 5.2)]
for (x, y, z, h) in FL:
    spot_light((x, y, z), (x*0.8, 0, h), 60000, 30, 0.12, (0.82, 0.9, 1.0))
    bpy.ops.mesh.primitive_cube_add(size=0.3, location=(x, y, z)); o = bpy.context.object; o.data.materials.append(mat_emit('fx', (0.9, 0.95, 1.0), 40))
volume_haze((34, 22, 9), (0, -9, 3.5), 0.007, 0.55)
tgt = empty((0, 0, 3.0)); cam = camera(32, dof_target=tgt, fstop=4.0)
for f in range(1, N+1, 6):
    u = ease(f / N); x = lerp(-6.5, 6.5, u); cam.location = (x, -15.0, 2.4); tgt.location = (x*0.6, 0, 3.0)
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
look_at(cam, tgt)
setup_render(a, N, a.fps); render(a, N)
