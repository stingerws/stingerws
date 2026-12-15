"""Shared helpers for all Jellyfish launch-film scenes (Blender 4.2+ / 5.x, bpy).
Run a scene either with a Blender binary:
    blender -b -P scenes/s01_spark.py -- --res 1920 1080 --samples 128 --out ../renders/s01/f_
or with the `bpy` pip module:
    python scenes/s01_spark.py --res 1920 1080 --samples 128 --out ../renders/s01/f_
Common flags: --res W H | --samples N | --fps N | --frames A B (render a sub-range) | --still F (single frame PNG)
              --device CPU|GPU | --save file.blend | --out PREFIX
"""
import bpy, sys, math, random, argparse, os
from mathutils import Vector, Euler

WARM = (1.0, 0.62, 0.26)
GOLD = (1.0, 0.78, 0.42)
COOL = (0.55, 0.7, 1.0)

def parse(default_frames):
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument('--res', nargs=2, type=int, default=[1920, 1080])
    p.add_argument('--samples', type=int, default=96)
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--frames', nargs=2, type=int, default=None)
    p.add_argument('--still', type=int, default=None)
    p.add_argument('--device', default='CPU')
    p.add_argument('--out', default='//renders/frame_')
    p.add_argument('--save', default=None)
    p.add_argument('--glow', action='store_true', help='compositor glare (needs a machine with OpenGL/EGL; headless CPU containers crash on Blender 5.x). Remotion adds its own bloom otherwise.')
    a = p.parse_args(argv)
    a.default_frames = default_frames
    return a

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def link(o):
    bpy.context.collection.objects.link(o); return o

def mat_emit(name, color, strength=5.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface']); return m

def mat_fresnel_glow(name, color, strength=6.0, base=(0.02, 0.02, 0.03)):
    """Bioluminescent look: emission driven by Layer Weight facing, soft transparent core."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.15; ramp.color_ramp.elements[1].position = 0.95
    nt.links.new(lw.outputs['Fresnel'], ramp.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1)
    mult = nt.nodes.new('ShaderNodeMath'); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = strength
    nt.links.new(ramp.outputs['Color'], mult.inputs[0]); nt.links.new(mult.outputs[0], em.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ramp.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mix.outputs[0], o.inputs['Surface']); return m

def mat_glass(name, tint=(0.8, 0.9, 1.0), rough=0.06, alpha_edge=(1.0, 0.7, 0.35), edge_strength=1.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = rough
    for k, v in (('Transmission Weight', 0.9), ('IOR', 1.45), ('Alpha', 0.9)):
        if k in b.inputs: b.inputs[k].default_value = v
    return m

def mat_principled(name, color, rough=0.5, metal=0.0, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_strength
    return m

def world(top=(0.012, 0.018, 0.04), bottom=(0.002, 0.003, 0.006), strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*bottom, 1); ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength; nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], o.inputs['Surface'])

def volume_haze(size=(30, 30, 14), center=(0, 0, 5), density=0.012, aniso=0.35):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); v = bpy.context.object; v.scale = size; v.display_type = 'WIRE'
    m = bpy.data.materials.new('haze'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    s = nt.nodes.new('ShaderNodeVolumeScatter'); s.inputs['Density'].default_value = density; s.inputs['Anisotropy'].default_value = aniso
    nt.links.new(s.outputs[0], nt.nodes['Material Output'].inputs['Volume']); v.data.materials.append(m); v.hide_render = False; return v

def area_light(loc, rot_deg, size, power, color=WARM, shape='RECTANGLE', size_y=None):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=[math.radians(r) for r in rot_deg]); l = bpy.context.object
    l.data.energy = power; l.data.color = color; l.data.shape = shape; l.data.size = size
    if size_y: l.data.size_y = size_y
    return l

def spot_light(loc, target, power, angle_deg=40, blend=0.5, color=WARM):
    bpy.ops.object.light_add(type='SPOT', location=loc); l = bpy.context.object
    l.data.energy = power; l.data.color = color; l.data.spot_size = math.radians(angle_deg); l.data.spot_blend = blend
    d = Vector(target) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return l

def camera(lens=35, sensor=36, dof_target=None, fstop=2.8):
    cam = bpy.data.cameras.new('cam'); cam.lens = lens; cam.sensor_width = sensor
    o = link(bpy.data.objects.new('cam', cam)); bpy.context.scene.camera = o
    if dof_target is not None:
        cam.dof.use_dof = True; cam.dof.focus_object = dof_target; cam.dof.aperture_fstop = fstop
    return o

def empty(loc=(0, 0, 0), name='target'):
    e = bpy.data.objects.new(name, None); e.location = loc; return link(e)

def look_at(cam, target):
    c = cam.constraints.new('TRACK_TO'); c.target = target; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

def key(obj, data_path, frame, value, idx=-1, interp='BEZIER'):
    """insert a keyframe on obj.<data_path>[idx] = value with smooth easing"""
    setattr(obj, data_path, value) if idx < 0 else None
    obj.keyframe_insert(data_path, frame=frame, index=idx)
    ad = obj.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves if hasattr(ad.action, 'fcurves') else []:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                if interp == 'BEZIER': kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def lerp3(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))

def path_camera(cam, pts, f0, f1):
    """pts: list of (x,y,z). Camera moves along a smooth spline between f0..f1 (smoothstep timing)."""
    n = len(pts) - 1
    for f in range(f0, f1 + 1, max(1, (f1 - f0) // 60)):
        u = ease((f - f0) / (f1 - f0)) * n; i = min(int(u), n - 1); t = u - i
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        c0 = Vector(pts[max(i - 1, 0)]); c1 = Vector(pts[min(i + 2, n)])
        t2, t3 = t * t, t * t * t
        p = 0.5 * ((2 * a) + (-c0 + b) * t + (2 * c0 - 5 * a + 4 * b - c1) * t2 + (-c0 + 3 * a - 3 * b + c1) * t3)
        cam.location = p; cam.keyframe_insert('location', frame=f)

def setup_render(a, nframes, fps=30):
    sc = bpy.context.scene; r = sc.render
    sc.render.fps = fps; sc.frame_start = 1; sc.frame_end = nframes
    r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = a.res; r.resolution_percentage = 100
    c = sc.cycles; c.samples = a.samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.volume_bounces = 1; c.transmission_bounces = 6
    if a.device.upper() == 'GPU':
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
            try:
                prefs.compute_device_type = t; prefs.get_devices()
                if any(d.type != 'CPU' for d in prefs.devices):
                    for d in prefs.devices: d.use = d.type != 'CPU'
                    c.device = 'GPU'; break
            except Exception: continue
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.film_transparent = False
    if getattr(a, 'glow', False): add_glow()
    r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'

def add_glow(threshold=0.6, size=7):
    """Compositor glare (bloom). Blender 4.x: scene node tree. Blender 5.x: compositing_node_group.
    Never leaves an empty compositor behind (an empty tree renders black)."""
    sc = bpy.context.scene
    try:
        if hasattr(sc, 'compositing_node_group'):                      # 5.x
            ng = bpy.data.node_groups.new('JF_Compositor', 'CompositorNodeTree')
            ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
            rl = ng.nodes.new('CompositorNodeRLayers'); gl = ng.nodes.new('CompositorNodeGlare'); out = ng.nodes.new('NodeGroupOutput')
            for k, v in (('glare_type', 'FOG_GLOW'), ('quality', 'HIGH')):
                if hasattr(gl, k):
                    try: setattr(gl, k, v)
                    except Exception: pass
            for name, val in (('Threshold', threshold), ('Strength', 0.9), ('Size', 0.55), ('Mix', 0.0)):
                if name in gl.inputs:
                    try: gl.inputs[name].default_value = val
                    except Exception: pass
            ng.links.new(rl.outputs['Image'], gl.inputs['Image']); ng.links.new(gl.outputs['Image'], out.inputs[0])
            sc.compositing_node_group = ng
        else:                                                          # 4.x
            sc.use_nodes = True; nt = sc.node_tree
            for n in list(nt.nodes): nt.nodes.remove(n)
            rl = nt.nodes.new('CompositorNodeRLayers'); gl = nt.nodes.new('CompositorNodeGlare'); out = nt.nodes.new('CompositorNodeComposite')
            gl.glare_type = 'FOG_GLOW'; gl.threshold = threshold; gl.quality = 'HIGH'; gl.size = size
            nt.links.new(rl.outputs['Image'], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], out.inputs['Image'])
    except Exception as e:
        print('[glow] compositor glare skipped:', repr(e))
        try:
            if hasattr(sc, 'compositing_node_group'): sc.compositing_node_group = None
            sc.use_nodes = False
        except Exception: pass

def render(a, nframes):
    sc = bpy.context.scene
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    if a.still is not None:
        sc.frame_set(a.still); sc.render.filepath = os.path.abspath(a.out + '_still.png'); bpy.ops.render.render(write_still=True); return
    f0, f1 = a.frames if a.frames else (1, nframes)
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.filepath = os.path.abspath(a.out); os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    bpy.ops.render.render(animation=True)

def add_motion_handler(fn):
    """fn(frame) is called before every frame is evaluated (procedural motion that keyframes can't express)."""
    def h(scene, *_): fn(scene.frame_current)
    bpy.app.handlers.frame_change_pre.append(h); return h

def jellyfish(loc=(0, 0, 0), scale=1.0, color=GOLD, tentacles=16, strength=7.0):
    """Returns dict(bell, tentacles[], update(frame_seconds)). Bioluminescent jellyfish used across scenes."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0, location=loc)
    bell = bpy.context.object; bell.name = 'jelly_bell'; bell.scale = (scale, scale, scale * 0.78)
    bpy.ops.object.shade_smooth()
    # cut the lower half-ish by flattening vertices below equator inwards (a cap-like bell)
    me = bell.data
    for v in me.vertices:
        if v.co.z < -0.1: v.co.z = -0.1 - (abs(v.co.z + 0.1)) * 0.25; v.co.x *= 1.0 + (v.co.z + 0.1) * 0.35; v.co.y *= 1.0 + (v.co.z + 0.1) * 0.35
    bell.data.materials.append(mat_fresnel_glow('jelly_bell_m', color, strength))
    rim_m = mat_emit('jelly_rim', color, 14.0)
    tents = []
    for i in range(tentacles):
        ang = i / tentacles * math.tau
        cu = bpy.data.curves.new(f't{i}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012 * scale; cu.bevel_resolution = 2
        sp = cu.splines.new('POLY'); sp.points.add(24)
        o = link(bpy.data.objects.new(f't{i}', cu)); cu.materials.append(rim_m); o.parent = bell if False else None
        tents.append((o, ang, random.uniform(0.7, 1.3), random.uniform(0, 6.28), random.uniform(1.6, 2.8)))
    def update(t):
        pulse = 1.0 + 0.08 * math.sin(t * 2.2); bell.scale = (scale * (1 + 0.04 * math.sin(t * 2.2 + 3.14)), scale * (1 + 0.04 * math.sin(t * 2.2 + 3.14)), scale * 0.78 * pulse)
        base = Vector(loc)
        for o, ang, spd, ph, ln in tents:
            sp = o.data.splines[0]; n = len(sp.points)
            for k, p in enumerate(sp.points):
                u = k / (n - 1); r = (0.78 + 0.1 * u) * scale * (1 - 0.15 * u)
                sway = math.sin(t * 1.4 * spd + ph + u * 4.0) * 0.18 * u * scale + math.sin(t * 0.7 + ph) * 0.1 * u * scale
                x = base.x + math.cos(ang) * r + sway * math.cos(ang + 1.57); y = base.y + math.sin(ang) * r + sway * math.sin(ang + 1.57)
                z = base.z - 0.1 * scale - u * ln * scale * (1 + 0.04 * math.sin(t * 2.2 + 3.14 + u * 3))
                p.co = (x, y, z, 1.0)
    update(0.0)
    return dict(bell=bell, tentacles=[t[0] for t in tents], update=update)
