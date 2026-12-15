"""S07 'Logo' (10 s, 300 f). The jellyfish of light rises, drifts away and leaves a soft halo - the logo + CTA are composited in Remotion on top.
Camera pulls back slowly; floating dust motes catch the light (shallow depth of field)."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
random.seed(7)

N = 300
a = parse(N); sc = reset(); world(top=(0.004, 0.006, 0.016), bottom=(0.001, 0.001, 0.002))
jf = jellyfish(loc=(0, 0, 0.0), scale=0.7, color=GOLD, strength=1.4)
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -6)); fl = bpy.context.object; fl.data.materials.append(mat_principled('floor', (0.01, 0.012, 0.02), 0.2))
bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.03); dust = bpy.context.object; dust.data.materials.append(mat_emit('dust', GOLD, 6.0))
motes = []
for i in range(220):
    o = bpy.data.objects.new('d', dust.data); link(o); o.location = (random.uniform(-7, 7), random.uniform(-2, 7), random.uniform(-4, 5)); s = random.uniform(0.5, 1.8); o.scale = (s, s, s); motes.append((o, Vector(o.location), random.uniform(0, 6.28)))
bpy.data.objects.remove(dust, do_unlink=True)
def drive(f):
    t = f / 30.0; k = ease(t / 1.5)
    jf['bell'].location = (0, 0, 0)
    for o, p, ph in motes: o.location = (p.x + math.sin(t * 0.4 + ph) * 0.3, p.y, p.z + t * 0.12)
    base = Vector((-4.6, 0, ease((t - 2.0) / 7.0) * 3.2 - 0.4)); jf['bell'].location = base
    jf['update'](t)
    for ob in jf['tentacles']: ob.location = base
add_motion_handler(drive)
area_light((0, -3, 3), (70, 0, 0), 3.0, 120, GOLD, 'DISK')
volume_haze((24, 14, 14), (0, 2, 1), 0.004, 0.45)
tgt = empty((0, 0, 0.9)); cam = camera(38, dof_target=tgt, fstop=1.8); look_at(cam, tgt)
for f in range(1, N + 1, 6):
    u = ease(f / N); cam.location = (lerp(0.4, -0.3, u), lerp(-6.0, -9.5, u), lerp(0.6, 1.6, u)); cam.keyframe_insert('location', frame=f)
    tgt.location = (0, 0, lerp(0.6, 2.4, u)); tgt.keyframe_insert('location', frame=f)
setup_render(a, N, a.fps); render(a, N)
