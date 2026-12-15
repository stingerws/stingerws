"""S03 'Converge' (6 s, 180 f). 700 motes of light drift in the dark and converge into the Jellyfish bell + tentacle silhouette."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
random.seed(7)

N = 180
a = parse(N); sc = reset(); world(top=(0.004, 0.006, 0.016), bottom=(0.001, 0.001, 0.002))
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.028); proto = bpy.context.object; proto.data.materials.append(mat_emit('mote', GOLD, 9.0))
pts = []
for i in range(520):                                    # bell: half ellipse outline + fill rings
    t = random.random(); th = math.pi * t; r = random.choice((1.0, 0.82, 0.6, 0.38))
    pts.append((math.cos(th) * 1.5 * r, 0.0, 1.6 * 0 + math.sin(th) * 1.15 * r + 0.3))
for k in range(18):                                     # tentacles
    x = -1.35 + 2.7 * k / 17
    for j in range(14): pts.append((x + math.sin(j * 0.6 + k) * 0.08, 0.0, 0.3 - j * 0.16))
motes = []
for p in pts:
    o = bpy.data.objects.new('m', proto.data); link(o)
    start = Vector((random.uniform(-9, 9), random.uniform(-3, 4), random.uniform(-4, 6)))
    motes.append((o, start, Vector(p), random.uniform(0.0, 0.35)))
bpy.data.objects.remove(proto, do_unlink=True)
def drive(f):
    t = f / N
    for o, s, e, d in motes:
        u = ease((t - d * 0.6) / 0.55); w = Vector((math.sin(f * 0.04 + s.x) * 0.5, 0, math.cos(f * 0.05 + s.z) * 0.4)) * (1 - u)
        o.location = s.lerp(e, u) + w
        sc_ = lerp(0.6, 1.0, u); o.scale = (sc_,) * 3
add_motion_handler(drive)
volume_haze((20, 12, 12), (0, 0, 1), 0.004, 0.4)
tgt = empty((0, 0, 0.4)); cam = camera(40, dof_target=tgt, fstop=2.4); look_at(cam, tgt)
for f in range(1, N+1, 6):
    u = ease(f / N); cam.location = (lerp(-1.2, 0.5, u), lerp(-10, -6.8, u), lerp(0.6, 0.5, u)); cam.keyframe_insert('location', frame=f)
setup_render(a, N, a.fps); render(a, N)
