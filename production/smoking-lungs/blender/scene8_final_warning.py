"""
SCENE 8 - FINAL WARNING (Blender part: 8A-8C)
Master timeline 51.72 s - 62.40 s  (frames 1552 - 1871)
The host outro 8D (62.40-64.76) is the AI-generated host shot, not Blender.

Narration: "Toh yaad rakhiye, cigarette ka har kash aapke phephdon ki sehat ko
khatre mein daal sakta hai. Apne phephdon ko bachaaiye, aur aisi hi adbhut
medical science ko samajhne ke liye jude rahiye..."

Two renders (same camera, same body, only the lungs differ):
  --variant healthy   frames 1552-1871 (the main plate)
  --variant damaged   frames 1614-1800 (the right half of the split screen)

In CapCut put the damaged render as an overlay at 53.80 s and mask it to the
RIGHT half (Mask > Split, feather 3%). Remove the mask/fade the overlay out at
about 59.5 s, so only the healthy body remains.

Shots (absolute frames):
  8A 1552-1613  full transparent body, lungs softly lit, slow 20 deg orbit
  8B 1614-1722  (split screen in the edit) chest framing, slow pull-back;
                healthy lungs breathe fully, damaged lungs are tar-stained
                and breathe shallowly
  8C 1723-1871  "bachaaiye" (1743): healthy lungs brighten, damaged render
                dims to black; from 1800 the glass body dissolves bottom-up
                into glowing particles that turn brand-orange and sweep
                towards the lens (wipe into the AI host shot at 1872)

Run:  blender -b -P scene8_final_warning.py -- --variant healthy --render
      blender -b -P scene8_final_warning.py -- --variant damaged --render
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

from mathutils import Vector  # noqa: E402
import dr3d_common as C  # noqa: E402

NAME = "scene8_final_warning"
args = C.parse_args()
if args.variant not in ("healthy", "damaged"):
    args.variant = "healthy"
DAMAGED = args.variant == "damaged"
scn = C.new_scene(NAME, 51.72, 62.40)
F0, F1 = scn.frame_start, scn.frame_end      # 1552 .. 1871
F_SPLIT = C.fr(53.8)                         # 1614
F_BACHAO = C.fr(58.1)                        # 1743
F_SPLIT_END = C.fr(59.5)                     # 1785
F_DISS = C.fr(60.0)                          # 1800
F_WIPE = C.fr(61.6)                          # 1848
if DAMAGED:
    scn.frame_start, scn.frame_end = F_SPLIT, F_DISS

C.world((0.003, 0.009, 0.011), 1.0)

# --------------------------------------------------------------------------
# Body + lungs
# --------------------------------------------------------------------------
glass, glass_fade = C.glass_skin_material("GlassSkin")
body = C.make_glass_human("GlassBody", glass, full_body=True)

# bottom-up dissolve: everything below a rising threshold becomes transparent
gnt = glass.node_tree
zc = C.texcoord(gnt, "Object")
zs = gnt.nodes.new("ShaderNodeSeparateXYZ")
gnt.links.new(zc, zs.inputs[0])
thr = gnt.nodes.new("ShaderNodeValue")
thr.name = "DissolveZ"
thr.outputs[0].default_value = -0.2
fac, _ = C.map_range(gnt, C.math_node(gnt, "SUBTRACT", thr.outputs[0], zs.outputs["Z"]), -0.03, 0.03)
gnt.links.new(fac, glass_fade.inputs[0])
DZ0, DZ1 = -0.15, 1.95
C.key_socket(thr.outputs[0], F_DISS, DZ0)
C.key_socket(thr.outputs[0], F_WIPE, DZ1)
C.set_interp(gnt, 'LINEAR', "default_value")


def z_to_frame(z):
    return F_DISS + (z - DZ0) / (DZ1 - DZ0) * (F_WIPE - F_DISS)


LUNG_Z = 1.25
lung_root = C.empty("LungPair", (0, 0.012, LUNG_Z), 0.05)
variant = "smoker" if DAMAGED else "healthy"
lung_mat, lnodes = C.lung_material("Lungs_" + variant, variant)
glow = C.add_lung_glow(lung_mat, (0.55, 0.42, 0.36) if DAMAGED else (1.0, 0.42, 0.38))
for side in "RL":
    C.make_lung("Lung_" + side, side, lung_mat, inflate=1.06 if DAMAGED else 1.0,
                rng_seed=8).parent = lung_root
tree_mat, _, _, _ = C.tissue_material("Tree", (0.86, 0.66, 0.6), (0.7, 0.5, 0.46),
                                      bump_scale=900)
tree, _ = C.make_trachea_bronchi("Trachea", tree_mat, top=0.16)
tree.parent = lung_root

if DAMAGED:
    C.key_socket(glow, F_SPLIT, 0.25)
    C.key_socket(glow, F_BACHAO, 0.25)
    C.key_socket(glow, F_SPLIT_END, 0.0)
else:
    C.key_socket(glow, F0, 0.0)
    C.key_socket(glow, F0 + 25, 0.35)
    C.key_socket(glow, F_BACHAO, 0.4)
    C.key_socket(glow, F_BACHAO + 20, 0.8)      # "bachaaiye": healthy lungs brighten
    C.key_socket(glow, F_DISS + 10, 0.9)

# lungs vanish when the dissolve front passes them
f_lung_gone = int(z_to_frame(LUNG_Z + 0.1))
for o in [lung_root] + list(lung_root.children):
    C.hide_between(o, None, f_lung_gone)

# breathing: healthy full and even, damaged shallow
amp = 0.012 if DAMAGED else 0.045
per = (2.0 if DAMAGED else 3.2) * C.FPS
f = F0 - 30
while f < F1 + per:
    for frac, s in ((0.0, 1.0), (0.5, 1.0 + amp)):
        lung_root.scale = (s, s, s)
        lung_root.keyframe_insert("scale", frame=int(f + frac * per))
    f += per

# --------------------------------------------------------------------------
# Particle dissolve (Geometry Nodes, deterministic)
# --------------------------------------------------------------------------
pmat = bpy.data.materials.new("DissolveParticles")
pmat.use_nodes = True
pnt = pmat.node_tree
pnt.nodes.clear()
po = pnt.nodes.new("ShaderNodeOutputMaterial")
pe = pnt.nodes.new("ShaderNodeEmission")
pnt.links.new(pe.outputs[0], po.inputs["Surface"])
pc = pe.inputs["Color"]
for fr_, col in ((F_DISS, (0.85, 0.95, 1.0)), (F_DISS + 30, (1.0, 0.75, 0.45)),
                 (F_WIPE, (1.0, 0.28, 0.0))):           # white -> brand orange
    C.key_socket(pc, fr_, (*col, 1))
C.key_socket(pe.inputs["Strength"], F_DISS, 6.0)
C.key_socket(pe.inputs["Strength"], F_WIPE, 4.0)

g = C.GN("Dissolve")
d = g.node("GeometryNodeDistributePointsOnFaces", distribute_method='RANDOM')
g.links.new(g.geo_in(), d.inputs["Mesh"])
C.sock(d, "Density").default_value = 9000
pts = d.outputs["Points"]
P = g.node("GeometryNodeInputPosition").outputs[0]
Pz = g.sep(P)[2]
t_i = g.math("ADD", g.math("MULTIPLY_ADD", g.math("SUBTRACT", Pz, DZ0),
                           (F_WIPE - F_DISS) / (DZ1 - DZ0), F_DISS),
             g.rand(-4, 4, 3))
age = g.math("MAXIMUM", 0.0, g.math("SUBTRACT", g.time_s(), t_i))
# swirl upward + curl-ish noise drift, then a final sweep towards the camera
nz = g.node("ShaderNodeTexNoise")
nz.noise_dimensions = '4D'
g.links.new(P, nz.inputs["Vector"])
g.links.new(g.math("MULTIPLY", g.time_s(), 0.01), nz.inputs["W"])
nz.inputs["Scale"].default_value = 2.0
noise_v = g.vmath('SUBTRACT', nz.outputs["Color"], (0.5, 0.5, 0.5))
drift = g.vmath('SCALE', noise_v, scale=g.math("MULTIPLY", age, 0.03))
rise = g.xyz(0, 0, g.math("MULTIPLY", age, 0.012))
sweep_t = g.math("MAXIMUM", 0.0, g.math("SUBTRACT", g.time_s(), F_WIPE - 6))
sweep = g.xyz(g.math("MULTIPLY", sweep_t, g.rand(-0.02, 0.02, 9)),
              g.math("MULTIPLY", sweep_t, -0.06),
              g.math("MULTIPLY", sweep_t, g.rand(-0.015, 0.02, 10)))
off = g.vmath('ADD', g.vmath('ADD', drift, rise), sweep)
sp = g.node("GeometryNodeSetPosition")
g.links.new(pts, sp.inputs["Geometry"])
g.links.new(off, sp.inputs["Offset"])
ico = g.node("GeometryNodeMeshIcoSphere")
ico.inputs["Radius"].default_value = 1.0
ico.inputs["Subdivisions"].default_value = 1
ins = g.node("GeometryNodeInstanceOnPoints")
g.links.new(sp.outputs[0], ins.inputs["Points"])
g.links.new(ico.outputs[0], ins.inputs["Instance"])
scale = g.math("MULTIPLY", g.math("MINIMUM", 1.0, g.math("DIVIDE", age, 3.0)),
               g.rand(0.0015, 0.004, 4))
scale = g.math("MULTIPLY", scale, g.math("GREATER_THAN", age, 0.0))
g.links.new(scale, ins.inputs["Scale"])
rl = g.node("GeometryNodeRealizeInstances")
g.links.new(ins.outputs[0], rl.inputs["Geometry"])
g.output(g.set_material(rl.outputs[0], pmat))

parts = bpy.data.objects.new("DissolveParticles", body.data.copy())
C.link(parts)
parts.data.materials.clear()
C.gn_modifier(parts, g)
if DAMAGED:
    parts.hide_render = True

# --------------------------------------------------------------------------
# Camera
# --------------------------------------------------------------------------
cam = C.camera("Cam_8", lens=35, clip_start=0.01, clip_end=100,
               dof={"fstop": 4.0, "distance": 2.0})
centre_body = Vector((0, 0, 0.98))


def cpos(f):
    if f < F_SPLIT:                              # 8A: wide 20 deg orbit
        t = C.ease_in_out((f - F0) / (F_SPLIT - F0))
        a = math.radians(C.lerp(-100, -80, t))
        return Vector((math.cos(a) * 2.05, math.sin(a) * 2.05, 1.05))
    if f < F_SPLIT_END:                          # 8B: chest -> pull back
        t = C.ease_in_out((f - F_SPLIT) / (F_SPLIT_END - F_SPLIT))
        return Vector((0, -0.72, 1.3)).lerp(Vector((0, -2.15, 1.06)), t)
    t = (f - F_SPLIT_END) / (F1 - F_SPLIT_END)   # 8C: gentle drift back
    return Vector((0, -2.15, 1.06)).lerp(Vector((0, -2.35, 1.02)), t)


def ctgt(f):
    if f < F_SPLIT:
        return centre_body
    if f < F_SPLIT_END:
        t = C.ease_in_out((f - F_SPLIT) / (F_SPLIT_END - F_SPLIT))
        return Vector((0, 0, 1.27)).lerp(centre_body, t)
    return centre_body


C.bake_camera(cam, range(F0, F1 + 1), cpos, ctgt)
for f in range(F0, F1 + 1):
    cam.data.dof.focus_distance = (cpos(f) - ctgt(f)).length
    cam.data.dof.keyframe_insert("focus_distance", frame=f)

# --------------------------------------------------------------------------
# Light + exposure moves
# --------------------------------------------------------------------------
C.light("Key", 'AREA', (-1.6, -1.8, 2.8), (0, 0, 1.2), 200, 4300, 1.2)
C.light("Rim", 'AREA', (1.4, 1.8, 2.4), (0, 0, 1.2), 260, 7500, 1.0, glossy=False)
C.light("Fill", 'AREA', (1.6, -1.4, 1.0), (0, 0, 1.0), 30, 6000, 2.0)
vs = scn.view_settings
if DAMAGED:       # damaged side dims and fades into darkness
    C.key(vs, "exposure", F_BACHAO, 0.0)
    C.key(vs, "exposure", F_SPLIT_END, -6.0)
else:             # healthy side brightens a touch
    C.key(vs, "exposure", F_BACHAO, 0.0)
    C.key(vs, "exposure", F_BACHAO + 20, 0.35)

C.report(f"{NAME} ({args.variant})", scn)
C.finish(scn, args, NAME)
