"""
Dr of 3D Animation - "How Cigarette Smoking Damages the Lungs"
Shared helpers for the Blender scene scripts (Scenes 3-8).

Tested with Blender 4.5 LTS. Written to also work with 4.2 LTS and 5.x
(engine names, material blend settings and action APIs are handled by the
compatibility helpers below).

Every scene script:
  * starts from an empty file,
  * uses ABSOLUTE frame numbers that match the master voiceover timeline
    (frame = seconds x 30), so a render of Scene 4 starts at frame 533,
  * renders 1080 x 1920 (9:16) at 30 fps,
  * contains no text objects of any kind (the brief forbids on-screen text).

Command-line options (put them after a lone "--"):
  --render            render after building (default: only build + save .blend)
  --preview           half resolution, few samples (fast check)
  --engine E          cycles (default) or eevee
  --samples N         Cycles samples (default 128, preview 16)
  --gpu               try to use the GPU for Cycles (CUDA/OptiX/HIP/Metal/oneAPI)
  --png               write a PNG sequence instead of an MP4
  --frames A-B        render only these absolute frames
  --out DIR           output folder (default: ./renders next to the scripts)
  --variant NAME      scene-specific variant (Scene 8 uses healthy/damaged)
"""

import bpy
import bmesh
import math
import os
import random
import sys
import argparse
from mathutils import Vector, Matrix, Quaternion, noise

FPS = 30
W, H = 1080, 1920

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def fr(seconds):
    """Seconds on the master timeline -> absolute frame number."""
    return int(round(seconds * FPS))


# --------------------------------------------------------------------------
# Arguments
# --------------------------------------------------------------------------

def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render", action="store_true")
    p.add_argument("--preview", action="store_true")
    p.add_argument("--engine", default="cycles", choices=["cycles", "eevee"])
    p.add_argument("--samples", type=int, default=0)
    p.add_argument("--gpu", action="store_true")
    p.add_argument("--png", action="store_true")
    p.add_argument("--frames", default="")
    p.add_argument("--out", default=os.path.join(SCRIPT_DIR, "renders"))
    p.add_argument("--variant", default="")
    p.add_argument("--still", type=int, default=-1,
                   help="render one absolute frame to PNG (for checking)")
    return p.parse_args(argv)


# --------------------------------------------------------------------------
# Scene / render setup
# --------------------------------------------------------------------------

def _enable_cycles():
    try:
        import addon_utils
        addon_utils.enable("cycles", default_set=True)
    except Exception:
        pass


def new_scene(name, t_in, t_out):
    """Empty file, timeline set to [t_in, t_out) seconds on the master clock."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _enable_cycles()
    scn = bpy.context.scene
    scn.name = name
    scn.render.fps = FPS
    scn.render.fps_base = 1.0
    scn.frame_start = fr(t_in)
    scn.frame_end = fr(t_out) - 1
    scn.frame_set(scn.frame_start)
    scn.render.resolution_x = W
    scn.render.resolution_y = H
    scn.render.resolution_percentage = 100
    scn.unit_settings.system = 'METRIC'
    # Colour management: AgX filmic look, slight contrast.
    vs = scn.view_settings
    for vt in ("AgX", "Filmic"):
        try:
            vs.view_transform = vt
            break
        except TypeError:
            continue
    for look in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            vs.look = look
            break
        except TypeError:
            continue
    return scn


def eevee_engine_id():
    items = [e.identifier for e in
             bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    for cand in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if cand in items:
            return cand
    return items[0]


def setup_render(scn, args, name, motion_blur=True):
    preview = args.preview
    if args.engine == "eevee":
        scn.render.engine = eevee_engine_id()
        ee = scn.eevee
        for attr, val in (("taa_render_samples", 16 if preview else 64),
                          ("use_raytracing", True),
                          ("use_shadows", True),
                          ("volumetric_tile_size", '4'),
                          ("use_volumetric_shadows", True)):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
    else:
        scn.render.engine = 'CYCLES'
        cy = scn.cycles
        cy.samples = args.samples or (16 if preview else 128)
        cy.use_denoising = True
        cy.max_bounces = 10
        cy.transmission_bounces = 10
        cy.transparent_max_bounces = 16
        cy.volume_bounces = 1
        cy.volume_step_rate = 2.0 if preview else 1.0
        cy.caustics_reflective = False
        cy.caustics_refractive = False
        cy.sample_clamp_indirect = 8.0
        if args.gpu:
            _try_gpu(scn)
    scn.render.use_motion_blur = motion_blur and not preview
    scn.render.resolution_percentage = 50 if preview else 100
    scn.render.film_transparent = False

    os.makedirs(args.out, exist_ok=True)
    suffix = ("_" + args.variant) if args.variant else ""
    tag = "_preview" if preview else ""
    if args.png or args.still >= 0:
        scn.render.image_settings.file_format = 'PNG'
        scn.render.image_settings.color_mode = 'RGB'
        scn.render.filepath = os.path.join(args.out, f"{name}{suffix}{tag}_")
    else:
        scn.render.image_settings.file_format = 'FFMPEG'
        ff = scn.render.ffmpeg
        ff.format = 'MPEG4'
        ff.codec = 'H264'
        ff.constant_rate_factor = 'HIGH'
        ff.ffmpeg_preset = 'GOOD'
        ff.audio_codec = 'NONE'
        scn.render.filepath = os.path.join(args.out, f"{name}{suffix}{tag}.mp4")
    if args.frames:
        a, b = args.frames.split("-")
        scn.frame_start, scn.frame_end = int(a), int(b)


def _try_gpu(scn):
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
            try:
                prefs.compute_device_type = backend
                prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == backend]
                if devs:
                    for d in prefs.devices:
                        d.use = d.type == backend
                    scn.cycles.device = 'GPU'
                    print(f"[dr3d] Using GPU backend {backend}")
                    return
            except TypeError:
                continue
    except Exception as e:
        print("[dr3d] GPU setup failed, using CPU:", e)


def finish(scn, args, name):
    """Save the .blend next to the renders and optionally render."""
    setup_render(scn, args, name)
    blend_dir = os.path.join(SCRIPT_DIR, "blend")
    os.makedirs(blend_dir, exist_ok=True)
    suffix = ("_" + args.variant) if args.variant else ""
    path = os.path.join(blend_dir, f"{name}{suffix}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print(f"[dr3d] Saved {path}")
    if args.still >= 0:
        scn.frame_set(args.still)
        scn.render.filepath = os.path.join(
            args.out, f"{name}{suffix}_still_{args.still:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[dr3d] Still written: {scn.render.filepath}")
    elif args.render:
        bpy.ops.render.render(animation=True)
        print(f"[dr3d] Render finished: {scn.render.filepath}")


# --------------------------------------------------------------------------
# Small maths helpers
# --------------------------------------------------------------------------

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0)) if e1 != e0 else (1.0 if x >= e1 else 0.0)
    return t * t * (3 - 2 * t)


def ease_in_out(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def kelvin_rgb(k):
    """Approximate black-body colour (linear-ish RGB) for a light."""
    t = k / 100.0
    if t <= 66:
        r = 1.0
        g = clamp((99.4708025861 * math.log(t) - 161.1195681661) / 255)
        b = 0.0 if t <= 19 else clamp(
            (138.5177312231 * math.log(t - 10) - 305.0447927307) / 255)
    else:
        r = clamp(329.698727446 * ((t - 60) ** -0.1332047592) / 255)
        g = clamp(288.1221695283 * ((t - 60) ** -0.0755148492) / 255)
        b = 1.0
    # sRGB -> linear
    return tuple(c ** 2.2 for c in (r, g, b))


def look_quat(eye, target, up=Vector((0, 0, 1))):
    """Quaternion that points a camera/light (-Z forward, +Y up) at target."""
    d = (Vector(target) - Vector(eye))
    if d.length < 1e-9:
        return Quaternion()
    return d.to_track_quat('-Z', 'Y') if abs(d.normalized().dot(up)) < 0.999 \
        else d.to_track_quat('-Z', 'X')


# --------------------------------------------------------------------------
# Keyframes (works with legacy and layered actions)
# --------------------------------------------------------------------------

def key(owner, path, frame, value=None, index=-1):
    if value is not None:
        if index >= 0:
            getattr(owner, path)[index] = value
        else:
            setattr(owner, path, value)
    owner.keyframe_insert(data_path=path, frame=frame, index=index)


def key_socket(socket, frame, value):
    socket.default_value = value
    socket.keyframe_insert("default_value", frame=frame)


def _iter_fcurves(action):
    if action is None:
        return []
    try:
        if len(action.fcurves):
            return list(action.fcurves)
    except Exception:
        pass
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out


def set_interp(id_data, interp='LINEAR', path_contains=None):
    ad = getattr(id_data, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in _iter_fcurves(ad.action):
        if path_contains and path_contains not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def hide_between(obj, f_show=None, f_hide=None):
    """Object visible (render + viewport) only from f_show until f_hide.
    f_show=None: visible from the start.  f_hide=None: stays visible."""
    for attr in ("hide_render", "hide_viewport"):
        if f_show is not None:
            key(obj, attr, f_show - 1, True)
            key(obj, attr, f_show, False)
        if f_hide is not None:
            key(obj, attr, f_hide - 1, False)
            key(obj, attr, f_hide, True)
    set_interp(obj, 'CONSTANT', "hide")


# --------------------------------------------------------------------------
# Objects
# --------------------------------------------------------------------------

def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_object(name, bm_or_mesh, mat=None, smooth=True):
    if isinstance(bm_or_mesh, bmesh.types.BMesh):
        me = bpy.data.meshes.new(name)
        bm_or_mesh.to_mesh(me)
        bm_or_mesh.free()
    else:
        me = bm_or_mesh
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, me)
    link(obj)
    if mat:
        me.materials.append(mat)
    return obj


def empty(name, loc=(0, 0, 0), size=0.1):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    return link(e)


def camera(name="Camera", lens=35, clip_start=0.01, clip_end=200, dof=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 36
    cd.clip_start = clip_start
    cd.clip_end = clip_end
    cam = link(bpy.data.objects.new(name, cd))
    cam.rotation_mode = 'QUATERNION'
    if dof:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = dof.get("fstop", 2.8)
        if "target" in dof:
            cd.dof.focus_object = dof["target"]
        if "distance" in dof:
            cd.dof.focus_distance = dof["distance"]
    bpy.context.scene.camera = cam
    return cam


def light(name, kind='AREA', loc=(0, 0, 3), target=(0, 0, 0), power=100,
          kelvin=5000, size=1.0, color=None, spot_size=None, glossy=True):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = power
    ld.color = color if color else kelvin_rgb(kelvin)
    if kind == 'AREA':
        ld.shape = 'RECTANGLE'
        ld.size = size
        ld.size_y = size * 0.5
    elif kind in ('POINT', 'SPOT'):
        ld.shadow_soft_size = size
    if kind == 'SPOT' and spot_size:
        ld.spot_size = spot_size
        ld.spot_blend = 0.6
    ob = link(bpy.data.objects.new(name, ld))
    if hasattr(ob, "visible_camera"):
        ob.visible_camera = False      # lights never appear as shapes in shot
        ob.visible_transmission = False  # ...not even seen through the glass body
        ob.visible_glossy = glossy       # False = no mirror-image of the light
    ob.location = loc
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = look_quat(loc, target)
    return ob


def world(color=(0.004, 0.012, 0.015), strength=1.0):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    return w, bg


def haze_box(size=(20, 20, 20), loc=(0, 0, 0), density=0.02, color=(0.6, 0.7, 0.75)):
    """Large cube with thin volume scatter = atmospheric haze."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    m = bpy.data.materials.new("Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*color, 1)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    o = mesh_object("Haze", bm, m, smooth=False)
    o.location = loc
    return o, vol


# --------------------------------------------------------------------------
# Material helpers
# --------------------------------------------------------------------------

def sock(node, name, out=False):
    """First ENABLED socket with this name (handles multi-type nodes).
    `name` may be a list of alternatives (socket names differ by version)."""
    if isinstance(name, (list, tuple)):
        for n in name:
            try:
                return sock(node, n, out)
            except KeyError:
                continue
        raise KeyError(f"{node.bl_idname} has none of {name}")
    socks = node.outputs if out else node.inputs
    for s in socks:
        if s.name == name and getattr(s, "enabled", True):
            return s
    for s in socks:
        if s.identifier == name:
            return s
    raise KeyError(f"{node.bl_idname} has no socket {name}")


def set_in(node, names, value):
    if isinstance(names, str):
        names = [names]
    for n in names:
        try:
            sock(node, n).default_value = value
            return True
        except KeyError:
            continue
    return False


def blended(mat):
    """Alpha-blended material (needed for fades in Eevee; harmless in Cycles)."""
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    elif hasattr(mat, "blend_method"):
        mat.blend_method = 'BLEND'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    out = nt.nodes.get("Material Output")
    return m, nt, bsdf, out


def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, sss=0.0,
               sss_radius=(1.0, 0.35, 0.2), sss_scale=0.01, coat=0.0,
               transmission=0.0, ior=1.4, alpha=1.0, emission=None,
               emission_strength=0.0, specular=0.5):
    m, nt, b, out = new_mat(name)
    set_in(b, "Base Color", (*color, 1))
    set_in(b, "Roughness", rough)
    set_in(b, ["Subsurface Weight", "Subsurface"], sss)
    set_in(b, "Subsurface Radius", sss_radius)
    set_in(b, "Subsurface Scale", sss_scale)
    set_in(b, ["Coat Weight", "Clearcoat"], coat)
    set_in(b, ["Transmission Weight", "Transmission"], transmission)
    set_in(b, "IOR", ior)
    set_in(b, "Alpha", alpha)
    set_in(b, ["Specular IOR Level", "Specular"], specular)
    if emission:
        set_in(b, ["Emission Color", "Emission"], (*emission, 1))
        set_in(b, "Emission Strength", emission_strength)
    if alpha < 1 or transmission > 0:
        blended(m)
    return m, nt, b


def mix_color(nt, fac, a, b):
    """ShaderNodeMix in RGBA mode. fac/a/b: socket or constant. Returns output."""
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = 'RGBA'
    n.blend_type = 'MIX'
    n.clamp_factor = True
    _feed(nt, sock_by_id(n, "Factor_Float"), fac)
    _feed(nt, sock_by_id(n, "A_Color"), a)
    _feed(nt, sock_by_id(n, "B_Color"), b)
    return sock_by_id(n, "Result_Color", out=True), n


def sock_by_id(node, ident, out=False):
    for s in (node.outputs if out else node.inputs):
        if s.identifier == ident:
            return s
    raise KeyError(ident)


def _feed(nt, socket, val):
    if isinstance(val, bpy.types.NodeSocket):
        nt.links.new(val, socket)
    elif isinstance(val, (tuple, list)) and len(val) == 3 and \
            socket.type == 'RGBA':
        socket.default_value = (*val, 1)
    else:
        socket.default_value = val


def math_node(nt, op, a, b=None, c=None, clamp_out=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp_out
    _feed(nt, n.inputs[0], a)
    if b is not None:
        _feed(nt, n.inputs[1], b)
    if c is not None:
        _feed(nt, n.inputs[2], c)
    return n.outputs[0]


def map_range(nt, val, fmin, fmax, tmin=0.0, tmax=1.0, smooth=True):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
    n.clamp = True
    _feed(nt, n.inputs["Value"], val)
    _feed(nt, n.inputs["From Min"], fmin)
    _feed(nt, n.inputs["From Max"], fmax)
    _feed(nt, n.inputs["To Min"], tmin)
    _feed(nt, n.inputs["To Max"], tmax)
    return n.outputs["Result"], n


def noise_tex(nt, scale=5.0, detail=4.0, rough=0.55, vector=None, w=None):
    n = nt.nodes.new("ShaderNodeTexNoise")
    if w is not None:
        n.noise_dimensions = '4D'
        n.inputs["W"].default_value = w
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if vector is not None:
        nt.links.new(vector, n.inputs["Vector"])
    return n


def voronoi_tex(nt, scale=5.0, feature='F1', vector=None, randomness=1.0):
    n = nt.nodes.new("ShaderNodeTexVoronoi")
    n.feature = feature
    n.inputs["Scale"].default_value = scale
    set_in(n, "Randomness", randomness)
    if vector is not None:
        nt.links.new(vector, n.inputs["Vector"])
    return n


def ramp(nt, fac, stops):
    """stops = [(pos, (r,g,b)), ...]"""
    n = nt.nodes.new("ShaderNodeValToRGB")
    els = n.color_ramp.elements
    while len(els) > len(stops):
        els.remove(els[-1])
    while len(els) < len(stops):
        els.new(0.5)
    for el, (pos, col) in zip(els, stops):
        el.position = pos
        el.color = (*col, 1) if len(col) == 3 else col
    _feed(nt, n.inputs["Fac"], fac)
    return n.outputs["Color"], n


def bump(nt, height, strength=0.3, distance=0.01, normal=None):
    n = nt.nodes.new("ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    nt.links.new(height, n.inputs["Height"])
    if normal is not None:
        nt.links.new(normal, n.inputs["Normal"])
    return n.outputs["Normal"]


def texcoord(nt, kind="Object", obj=None):
    n = nt.nodes.new("ShaderNodeTexCoord")
    if obj is not None:
        n.object = obj
    return n.outputs[kind]


# ---- Signature materials of the film ------------------------------------

def tissue_material(name, base=(0.62, 0.18, 0.17), dark=(0.36, 0.06, 0.07),
                    wet=0.6, bump_scale=60.0, bump_strength=0.25,
                    sss_scale=0.004, coord="Object"):
    """Moist living tissue: SSS, mottled colour, fine bump, wet coat."""
    m, nt, b = principled(name, base, rough=0.38, sss=0.35,
                          sss_radius=(1.0, 0.3, 0.18), sss_scale=sss_scale,
                          coat=wet, specular=0.5)
    set_in(b, ["Coat Roughness"], 0.12)
    tc = texcoord(nt, coord)
    n1 = noise_tex(nt, bump_scale * 0.08, 5, 0.6, tc)
    col, _ = ramp(nt, n1.outputs["Fac"], [(0.3, dark), (0.7, base)])
    nt.links.new(col, sock(b, "Base Color"))
    n2 = noise_tex(nt, bump_scale, 8, 0.65, tc)
    nrm = bump(nt, n2.outputs["Fac"], bump_strength, 0.002)
    nt.links.new(nrm, sock(b, "Normal"))
    return m, nt, b, col


def glass_skin_material(name="GlassSkin", tint=(0.55, 0.8, 1.0), rim=4.0,
                        rim_color=(0.35, 0.75, 1.0)):
    """Clear, faintly blue body shell with a glowing fresnel rim.
    Returns material and the 'Fade' socket owner (Mix factor: 0=visible,
    1=fully gone) so scripts can fade the body out."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    glass = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_in(glass, "Base Color", (*tint, 1))
    set_in(glass, ["Transmission Weight", "Transmission"], 1.0)
    set_in(glass, "Roughness", 0.18)
    set_in(glass, ["Specular IOR Level", "Specular"], 0.0)  # no hard light reflections; rim glow defines the shape
    set_in(glass, "IOR", 1.05)  # low IOR: keeps organs readable, no heavy distortion
    set_in(glass, "Alpha", 0.35)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rim_color, 1)
    em.inputs["Strength"].default_value = rim
    rimf = math_node(nt, "POWER", lw.outputs["Facing"], 3.0)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rimf, mix.inputs[0])
    nt.links.new(glass.outputs[0], mix.inputs[1])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(glass.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    # Fade-out control
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    fade = nt.nodes.new("ShaderNodeMixShader")
    fade.name = "Fade"
    fade.inputs[0].default_value = 0.0
    nt.links.new(mix.outputs[0], fade.inputs[1])
    nt.links.new(tr.outputs[0], fade.inputs[2])
    nt.links.new(fade.outputs[0], out.inputs["Surface"])
    blended(m)
    return m, fade


def emission_material(name, color, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, em


# --------------------------------------------------------------------------
# Splines, tubes, airway geometry
# --------------------------------------------------------------------------

class Path:
    """Centripetal Catmull-Rom spline through points, arc-length parametrised.
    path.at(u) / path.tangent(u) with u in [0, 1]."""

    def __init__(self, pts, res=40):
        P = [Vector(p) for p in pts]
        P = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
        dense = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for k in range(res):
                t = k / res
                dense.append(self._cr(p0, p1, p2, p3, t))
        dense.append(P[-2])
        self.pts = dense
        self.cum = [0.0]
        for a, b in zip(dense, dense[1:]):
            self.cum.append(self.cum[-1] + (b - a).length)
        self.length = self.cum[-1]

    @staticmethod
    def _cr(p0, p1, p2, p3, t, alpha=0.5):
        def tj(ti, a, b):
            return ti + max((b - a).length, 1e-6) ** alpha
        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        tt = lerp(t1, t2, t)
        a1 = p0 * ((t1 - tt) / (t1 - t0)) + p1 * ((tt - t0) / (t1 - t0))
        a2 = p1 * ((t2 - tt) / (t2 - t1)) + p2 * ((tt - t1) / (t2 - t1))
        a3 = p2 * ((t3 - tt) / (t3 - t2)) + p3 * ((tt - t2) / (t3 - t2))
        b1 = a1 * ((t2 - tt) / (t2 - t0)) + a2 * ((tt - t0) / (t2 - t0))
        b2 = a2 * ((t3 - tt) / (t3 - t1)) + a3 * ((tt - t1) / (t3 - t1))
        return b1 * ((t2 - tt) / (t2 - t1)) + b2 * ((tt - t1) / (t2 - t1))

    def at(self, u):
        s = clamp(u) * self.length
        lo, hi = 0, len(self.cum) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.cum[mid] < s:
                lo = mid
            else:
                hi = mid
        seg = self.cum[hi] - self.cum[lo]
        t = 0 if seg == 0 else (s - self.cum[lo]) / seg
        return self.pts[lo].lerp(self.pts[hi], t)

    def u_of_point(self, p):
        """Arc-length parameter of the dense sample nearest to p."""
        p = Vector(p)
        best = min(range(len(self.pts)), key=lambda i: (self.pts[i] - p).length)
        return self.cum[best] / self.length

    def tangent(self, u, du=0.002):
        a = self.at(max(0, u - du))
        b = self.at(min(1, u + du))
        return (b - a).normalized()


def make_tube(name, path, radius_fn, n_around=48, n_along=400, mat=None,
              start_normal=Vector((0, 0, -1)), inward=True):
    """Tube along `path`. radius_fn(u, theta, direction) -> radius.
    theta = 0 points along `start_normal` (parallel transported), so for an
    airway starting horizontally, theta=0 is the floor (tongue side)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    T = path.tangent(0)
    N = (start_normal - T * start_normal.dot(T))
    if N.length < 1e-6:
        N = T.orthogonal()
    N.normalize()
    rings = []
    prevT = T
    for i in range(n_along + 1):
        u = i / n_along
        c = path.at(u)
        T = path.tangent(u)
        # parallel transport of N
        axis = prevT.cross(T)
        if axis.length > 1e-8:
            ang = prevT.angle(T)
            N = Matrix.Rotation(ang, 3, axis.normalized()) @ N
        N = (N - T * N.dot(T)).normalized()
        B = T.cross(N)
        prevT = T
        ring = []
        for j in range(n_around):
            th = 2 * math.pi * j / n_around
            d = N * math.cos(th) + B * math.sin(th)
            ring.append(bm.verts.new(c + d * radius_fn(u, th, d)))
        rings.append(ring)
    circ = 2 * math.pi * radius_fn(0.5, 0, N)
    for i in range(n_along):
        for j in range(n_around):
            j2 = (j + 1) % n_around
            q = [rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]]
            if inward:
                q.reverse()
            f = bm.faces.new(q)
            uvs = [(j / n_around, i / n_along * path.length / circ),
                   ((j + 1) / n_around, i / n_along * path.length / circ),
                   ((j + 1) / n_around, (i + 1) / n_along * path.length / circ),
                   (j / n_around, (i + 1) / n_along * path.length / circ)]
            if inward:
                uvs.reverse()
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
    return mesh_object(name, bm, mat)


def cone_segment(bm, a, b, ra, rb, sides=12):
    a, b = Vector(a), Vector(b)
    T = (b - a).normalized()
    N = T.orthogonal().normalized()
    B = T.cross(N)
    ring_a, ring_b = [], []
    for j in range(sides):
        th = 2 * math.pi * j / sides
        d = N * math.cos(th) + B * math.sin(th)
        ring_a.append(bm.verts.new(a + d * ra))
        ring_b.append(bm.verts.new(b + d * rb))
    for j in range(sides):
        j2 = (j + 1) % sides
        bm.faces.new([ring_a[j], ring_a[j2], ring_b[j2], ring_b[j]])
    return ring_a, ring_b


def add_sphere(bm, center, r, subdiv=2):
    res = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    for v in res["verts"]:
        v.co += Vector(center)
    return res["verts"]


def bronchial_tree(root, direction, length, radius, depth, rng,
                   spread=0.55, out_segments=None, inside=None, attract=None):
    """Recursive branching airway (exterior view).
    inside(p) -> bool keeps branches within the lung; attract(rng) returns a
    point that branches lean towards (fills the lung volume naturally).
    Returns list of (start, end, r_start, r_end, depth)."""
    if out_segments is None:
        out_segments = []
    d = Vector(direction).normalized()
    root = Vector(root)
    L = length
    end = root + d * L
    if inside is not None:
        tries = 0
        while not inside(end) and tries < 6:
            L *= 0.7
            end = root + d * L
            tries += 1
        if not inside(end) and depth < 7:
            return out_segments
    out_segments.append((root, end, radius, radius * 0.82, depth))
    if depth <= 0:
        return out_segments
    perp = d.orthogonal().normalized()
    perp = Matrix.Rotation(rng.uniform(0, 2 * math.pi), 3, d) @ perp
    for sgn in (1, -1):
        ang = spread * rng.uniform(0.75, 1.2)
        nd = (Matrix.Rotation(sgn * ang, 3, perp) @ d)
        if attract is not None:
            to = (attract(rng) - end)
            if to.length > 1e-6:
                nd = (nd + to.normalized() * 0.6).normalized()
        bronchial_tree(end, nd, L * rng.uniform(0.7, 0.82),
                       radius * 0.72, depth - 1, rng, spread, out_segments,
                       inside, attract)
    return out_segments


def segments_to_object(name, segments, mat, sides=10, min_sides=6):
    bm = bmesh.new()
    for (a, b, ra, rb, depth) in segments:
        s = max(min_sides, int(sides * (0.6 + 0.08 * depth)))
        cone_segment(bm, a, b, ra, rb, s)
        add_sphere(bm, b, rb * 1.02, 1)
    return mesh_object(name, bm, mat)


# --------------------------------------------------------------------------
# Procedural lungs
# --------------------------------------------------------------------------

def make_lung(name, side, mat, size=1.0, inflate=1.0, rng_seed=1, res=(72, 56)):
    """side = 'R' (patient right, world -X) or 'L' (patient left, world +X).
    Patient faces -Y. Approximate adult proportions in metres
    (height ~0.24, depth ~0.17, width ~0.11)."""
    s = -1.0 if side == 'R' else 1.0
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=res[0], v_segments=res[1], radius=1.0)
    hw, hd, hh = 0.062 * inflate, 0.09 * inflate, 0.135 * (1 + (inflate - 1) * 0.6)
    if side == 'R':
        hh *= 0.95  # right lung a bit shorter (liver below)
        hw *= 1.06  # and wider
    for v in bm.verts:
        x, y, z = v.co
        # apex taper + rounded top
        if z > 0:
            k = 1 - 0.32 * z ** 2
            x *= k
            y *= k * 0.95
            z *= 1 - 0.12 * z  # rounded dome apex, not a point
        # anterior border thinner
        if y < 0:
            y *= 0.82
        # medial surface flatter (towards the heart/mediastinum)
        if s * x < 0:
            x *= 0.62
        px, py, pz = x * hw, y * hd, z * hh
        # concave diaphragmatic base
        rr = clamp((x * x + y * y))
        base = -hh + 0.04 * size * (1 - rr) * inflate
        if pz < base:
            pz = base + (pz - base) * 0.15
        # hilum dent on the medial face
        if s * x < 0:
            g = math.exp(-((pz - 0.015) / 0.03) ** 2 - ((py - 0.005) / 0.03) ** 2)
            px += s * 0.012 * g
        # cardiac notch (left lung, antero-inferior medial)
        if side == 'L' and s * x < 0.2 and py < 0.0 and pz < 0.02:
            g = math.exp(-((pz + 0.05) / 0.055) ** 2 - ((py + 0.05) / 0.05) ** 2)
            px += 0.012 * g
        v.co = Vector((px, py, pz))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    # fissures (shallow grooves) + gentle organic noise
    nobl = Vector((0, 0.55, 0.83)).normalized()
    for v in bm.verts:
        p = v.co
        d = p.dot(nobl) - 0.005
        groove = 0.0035 * math.exp(-(d / 0.0025) ** 2)
        if side == 'R' and p.y < 0.01:
            d2 = p.z - 0.025
            groove += 0.003 * math.exp(-(d2 / 0.0022) ** 2) * smoothstep(0.02, -0.02, p.y)
        n = noise.noise(p * 18 + Vector((rng_seed, 0, 0))) * 0.002
        v.co = p - v.normal * groove + v.normal * n
    for v in bm.verts:
        v.co *= size
    obj = mesh_object(name, bm, mat)
    obj.location = (s * 0.068 * size, 0, 0)
    return obj


def lung_material(name, variant="healthy", haze_driver=False):
    """healthy / emphysema / smoker. Returns (material, nodes dict)."""
    if variant == "healthy":
        base, dark = (0.78, 0.36, 0.38), (0.55, 0.2, 0.24)
    elif variant == "emphysema":
        base, dark = (0.66, 0.5, 0.48), (0.25, 0.2, 0.18)
    else:  # smoker: patchy tar staining + early emphysema
        base, dark = (0.55, 0.36, 0.33), (0.2, 0.14, 0.12)
    m, nt, b = principled(name, base, rough=0.42, sss=0.3,
                          sss_radius=(1.0, 0.35, 0.25), sss_scale=0.01,
                          coat=0.35)
    tc = texcoord(nt, "Object")
    # spongy alveolar micro-texture
    vor = voronoi_tex(nt, 420 if variant == "healthy" else 160, 'F1', tc)
    if variant in ("emphysema", "smoker"):
        # enlarged, merged air spaces read as coarse cells on the surface
        vor2 = voronoi_tex(nt, 60, 'DISTANCE_TO_EDGE', tc)
        height = vor2.outputs["Distance"]
    else:
        height = vor.outputs["Distance"]
    nrm = bump(nt, height, 0.35 if variant != "healthy" else 0.2, 0.002)
    nt.links.new(nrm, sock(b, "Normal"))
    mott = noise_tex(nt, 9.0, 6, 0.65, tc)
    if variant == "healthy":
        col, _ = ramp(nt, mott.outputs["Fac"], [(0.35, dark), (0.65, base)])
    else:
        # tar / pigment blotches
        spots = noise_tex(nt, 22.0, 8, 0.7, tc)
        c1, _ = ramp(nt, mott.outputs["Fac"], [(0.35, dark), (0.62, base)])
        lo_ = 0.46 if variant == "smoker" else 0.55
        msk, _ = map_range(nt, spots.outputs["Fac"], lo_, lo_ + 0.12)
        c2 = (0.08, 0.06, 0.05) if variant == "smoker" else (0.2, 0.18, 0.17)
        col, _ = mix_color(nt, msk, c1, c2)
    nt.links.new(col, sock(b, "Base Color"))
    nodes = {"bsdf": b, "nt": nt, "color": col}
    # Optional "smoke haze" spreading from the hilum (Scene 3D)
    if haze_driver:
        ctr = empty(name + "_HazeCenter", (0, 0.01, 0.02), 0.02)
        dist = texcoord(nt, "Object", ctr)
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = 'LENGTH'
        nt.links.new(dist, ln.inputs[0])
        rad = nt.nodes.new("ShaderNodeValue")
        rad.name = "HazeRadius"
        rad.outputs[0].default_value = 0.0
        diff = math_node(nt, "SUBTRACT", rad.outputs[0], ln.outputs["Value"])
        fac, _ = map_range(nt, diff, -0.02, 0.03, 0.0, 0.55)
        hz, _ = mix_color(nt, fac, col, (0.42, 0.38, 0.33))
        nt.links.new(hz, sock(b, "Base Color"))
        nodes["haze_radius"] = rad
        nodes["haze_center"] = ctr
    return m, nodes


def add_lung_glow(m, color=(1.0, 0.45, 0.4)):
    """Adds a keyable soft emission to a lung material (Scene 8)."""
    b = m.node_tree.nodes.get("Principled BSDF")
    set_in(b, ["Emission Color", "Emission"], (*color, 1))
    set_in(b, "Emission Strength", 0.0)
    return sock(b, "Emission Strength")


def make_trachea_bronchi(name, mat, carina=Vector((0, 0.01, 0.07)), size=1.0,
                         top=0.16, seed=3, depth=5):
    """Exterior trachea + main bronchi + branching inside each lung.
    Coordinates are relative to the lung pair (same frame as make_lung)."""
    rng = random.Random(seed)
    carina = Vector(carina) * size
    segs = []
    tr_top = carina + Vector((0, -0.006, top)) * size
    segs.append((tr_top, carina, 0.009 * size, 0.0085 * size, 9))

    def region(sx):
        c = Vector((sx * 0.072, 0.0, -0.01)) * size
        semi = Vector((0.05, 0.075, 0.115)) * size

        def inside(p):
            q = p - c
            return (q.x / semi.x) ** 2 + (q.y / semi.y) ** 2 + (q.z / semi.z) ** 2 < 0.8

        def attract(r):
            while True:
                q = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
                if q.length < 1:
                    return c + Vector((q.x * semi.x, q.y * semi.y, q.z * semi.z)) * 0.85
        return inside, attract

    # right main bronchus: wider, shorter, steeper. Left: longer, more horizontal.
    for sx, dvec, L, r in ((-1, Vector((-0.5, 0.05, -0.86)), 0.028, 0.0068),
                           (1, Vector((0.75, 0.05, -0.66)), 0.042, 0.0058)):
        main_end = carina + dvec.normalized() * L * size
        segs.append((carina, main_end, r * size, r * 0.9 * size, 8))
        inside, attract = region(sx)
        for k in range(3 if sx < 0 else 2):          # lobar bronchi: 3 right, 2 left
            ld = Vector((sx * rng.uniform(0.2, 0.6), rng.uniform(-0.4, 0.4),
                         (0.7, -0.4, -1.0)[k] if sx < 0 else (0.5, -1.0)[k]))
            bronchial_tree(main_end, ld, 0.026 * size, r * 0.75 * size, depth,
                           rng, 0.45, segs, inside, attract)
    obj = segments_to_object(name, segs, mat, sides=14)
    return obj, segs


# --------------------------------------------------------------------------
# Procedural glass human figure (metaballs -> mesh)
# --------------------------------------------------------------------------

_MB_K = 0.57  # metaball ellipsoid: semi-axis ~= 0.57 * radius * size (threshold 0.6)


def _mb_ellipsoid(mb, c, semi):
    e = mb.elements.new()
    e.type = 'ELLIPSOID'
    e.co = c
    e.radius = 1.0
    e.size_x, e.size_y, e.size_z = (s / _MB_K for s in semi)
    e.stiffness = 2.0
    return e


def _mb_capsule(mb, a, b, r):
    a, b = Vector(a), Vector(b)
    e = mb.elements.new()
    e.type = 'CAPSULE'
    e.co = (a + b) / 2
    e.radius = r / _MB_K
    e.size_x = (b - a).length / 2  # capsule half-length is absolute
    e.rotation = Vector((1, 0, 0)).rotation_difference((b - a).normalized())
    e.stiffness = 2.0
    return e


def make_glass_human(name, mat, full_body=True, resolution=0.012):
    """Gender-neutral adult mannequin, 1.75 m, facing -Y, feet at z=0.
    It is a smooth stand-in: the glass shader hides the lack of surface
    detail. For a detailed body, import a free model (see README) and give
    it the same material."""
    mb = bpy.data.metaballs.new(name + "_MB")
    mb.resolution = resolution
    mb.render_resolution = resolution
    mb.threshold = 0.6
    E, C = _mb_ellipsoid, _mb_capsule
    E(mb, (0, 0, 1.635), (0.074, 0.092, 0.108))          # cranium
    E(mb, (0, -0.022, 1.565), (0.058, 0.066, 0.058))      # jaw / face
    E(mb, (0, -0.088, 1.605), (0.012, 0.018, 0.022))      # nose
    E(mb, (0, -0.07, 1.548), (0.028, 0.02, 0.012))        # lips
    C(mb, (0, 0.005, 1.53), (0, 0.01, 1.43), 0.052)       # neck
    E(mb, (0, 0.0, 1.30), (0.165, 0.105, 0.16))           # chest
    E(mb, (0, 0.005, 1.12), (0.145, 0.095, 0.13))         # abdomen
    E(mb, (0, 0.01, 0.97), (0.165, 0.1, 0.1))             # pelvis
    for s in (-1, 1):
        E(mb, (s * 0.185, 0.005, 1.41), (0.06, 0.055, 0.055))   # shoulder
        if full_body:
            C(mb, (s * 0.2, 0.005, 1.39), (s * 0.235, 0.02, 1.12), 0.043)  # upper arm
            C(mb, (s * 0.235, 0.02, 1.12), (s * 0.255, -0.01, 0.87), 0.036)  # forearm
            E(mb, (s * 0.258, -0.012, 0.79), (0.022, 0.04, 0.075))  # hand
            C(mb, (s * 0.09, 0.01, 0.93), (s * 0.1, 0.0, 0.5), 0.068)   # thigh
            C(mb, (s * 0.1, 0.0, 0.5), (s * 0.1, 0.02, 0.09), 0.048)    # shin
            E(mb, (s * 0.1, -0.035, 0.04), (0.042, 0.11, 0.035))   # foot
    ob = link(bpy.data.objects.new(name + "_MBobj", mb))
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.ops.object.convert(target='MESH')
    body = bpy.context.view_layer.objects.active
    body.name = name
    for p in body.data.polygons:
        p.use_smooth = True
    body.data.materials.clear()
    body.data.materials.append(mat)
    return body


# --------------------------------------------------------------------------
# Geometry Nodes helper
# --------------------------------------------------------------------------

class GN:
    """Tiny builder for Geometry Nodes trees from Python."""

    def __init__(self, name):
        self.tree = bpy.data.node_groups.new(name, 'GeometryNodeTree')
        self.nodes = self.tree.nodes
        self.links = self.tree.links
        self.inputs = {}
        self.tree.interface.new_socket("Geometry", in_out='INPUT',
                                       socket_type='NodeSocketGeometry')
        self.tree.interface.new_socket("Geometry", in_out='OUTPUT',
                                       socket_type='NodeSocketGeometry')
        self.n_in = self.nodes.new("NodeGroupInput")
        self.n_out = self.nodes.new("NodeGroupOutput")

    def add_input(self, name, kind='NodeSocketFloat', default=0.0):
        s = self.tree.interface.new_socket(name, in_out='INPUT', socket_type=kind)
        try:
            s.default_value = default
        except Exception:
            pass
        self.inputs[name] = s
        return self.n_in.outputs[name]

    def geo_in(self):
        return self.n_in.outputs["Geometry"]

    def output(self, geo):
        self.links.new(geo, self.n_out.inputs["Geometry"])

    def node(self, idname, **props):
        n = self.nodes.new(idname)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def feed(self, socket, val):
        if isinstance(val, bpy.types.NodeSocket):
            self.links.new(val, socket)
        else:
            socket.default_value = val

    def math(self, op, a, b=None, c=None):
        n = self.node("ShaderNodeMath", operation=op)
        self.feed(n.inputs[0], a)
        if b is not None:
            self.feed(n.inputs[1], b)
        if c is not None:
            self.feed(n.inputs[2], c)
        return n.outputs[0]

    def vmath(self, op, a, b=None, scale=None):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self.feed(n.inputs[0], a)
        if b is not None:
            self.feed(n.inputs[1], b)
        if scale is not None:
            self.feed(n.inputs["Scale"], scale)
        return n.outputs["Vector"] if op != 'LENGTH' else n.outputs["Value"]

    def xyz(self, x=0.0, y=0.0, z=0.0):
        n = self.node("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self.feed(n.inputs[i], v)
        return n.outputs[0]

    def sep(self, vec):
        n = self.node("ShaderNodeSeparateXYZ")
        self.feed(n.inputs[0], vec)
        return n.outputs

    def rand(self, lo=0.0, hi=1.0, seed=0, id_socket=None):
        n = self.node("FunctionNodeRandomValue", data_type='FLOAT')
        sock(n, "Min").default_value = lo
        sock(n, "Max").default_value = hi
        sock(n, "Seed").default_value = seed
        if id_socket is not None:
            self.links.new(id_socket, sock(n, "ID"))
        return sock(n, "Value", out=True)

    def store(self, geo, name, value, domain='POINT', dtype='FLOAT'):
        n = self.node("GeometryNodeStoreNamedAttribute", data_type=dtype,
                      domain=domain)
        self.links.new(geo, n.inputs["Geometry"])
        n.inputs["Name"].default_value = name
        self.feed(sock(n, "Value"), value)
        return n.outputs["Geometry"]

    def attr(self, name, dtype='FLOAT'):
        n = self.node("GeometryNodeInputNamedAttribute", data_type=dtype)
        n.inputs["Name"].default_value = name
        return sock(n, "Attribute", out=True)

    def time_s(self):
        n = self.node("GeometryNodeInputSceneTime")
        return n.outputs["Frame"]

    def set_material(self, geo, mat):
        n = self.node("GeometryNodeSetMaterial")
        self.links.new(geo, n.inputs["Geometry"])
        n.inputs["Material"].default_value = mat
        return n.outputs["Geometry"]

    def smooth(self, geo):
        n = self.node("GeometryNodeSetShadeSmooth")
        self.links.new(geo, n.inputs["Geometry"])
        return n.outputs[0]


def gn_modifier(obj, gn, values=None):
    mod = obj.modifiers.new(gn.tree.name, 'NODES')
    mod.node_group = gn.tree
    for name, val in (values or {}).items():
        mod[gn.inputs[name].identifier] = val
    return mod


def key_gn(obj, mod, gn, name, frame, value):
    ident = gn.inputs[name].identifier
    mod[ident] = value
    obj.keyframe_insert(data_path=f'modifiers["{mod.name}"]["{ident}"]',
                        frame=frame)


# --------------------------------------------------------------------------
# Camera animation baked from Python (deterministic, frame-exact)
# --------------------------------------------------------------------------

def bake_camera(cam, frames, pos_fn, target_fn, up=Vector((0, 0, 1)),
                roll_fn=None):
    """For each frame f: location = pos_fn(f), looks at target_fn(f)."""
    prev = None
    for f in frames:
        p = Vector(pos_fn(f))
        t = Vector(target_fn(f))
        q = look_quat(p, t, up)
        if roll_fn:
            q = q @ Quaternion((0, 0, 1), roll_fn(f))
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy()
        cam.location = p
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
    set_interp(cam, 'LINEAR')


def bake_object_path(obj, frames, pos_fn):
    for f in frames:
        obj.location = Vector(pos_fn(f))
        obj.keyframe_insert("location", frame=f)
    set_interp(obj, 'LINEAR')


def phase_from_rate(f0, f1, rate_fn):
    """Integrate a time-varying rate (cycles per second) into a phase (radians)
    per frame, so slowing beat frequency never makes motion jump."""
    out = {}
    ph = 0.0
    for f in range(f0, f1 + 1):
        out[f] = ph
        ph += 2 * math.pi * rate_fn(f) / FPS
    return out


def report(name, scn):
    print(f"[dr3d] {name}: frames {scn.frame_start}-{scn.frame_end} "
          f"({(scn.frame_end - scn.frame_start + 1) / FPS:.2f} s), "
          f"{len(bpy.data.objects)} objects")
