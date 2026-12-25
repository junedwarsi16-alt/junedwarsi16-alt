"""
SCENE 3 - SMOKE ENTERS THE HUMAN BODY
Master timeline 8.90 s - 17.76 s  (frames 267 - 532)

Narration: "Darasal, jab aap cigarette ka dhuaan andar kheenchte hain, toh
usmein maujood hazaaron haanikaarak chemicals aapke shwasan tantra mein
pravesh kar jaate hain."

Shots (absolute frames):
  3A 267-335  exterior side view of the glass head; smoke reaches the lips at 330
  3B 336-404  camera enters the mouth, over the tongue, down the throat,
              through the vocal folds
  3C 405-473  down the trachea (cartilage rings); amber "chemicals" flare 423-438
  3D 474-532  camera pulls out through the wall to a wide view of the glass
              torso; grey haze spreads into the bronchial tree and lungs; then
              pushes towards the right main bronchus (leads into Scene 4)

The real smoker's face -> glass head dissolve at the very start of 3A is done
in CapCut (cross-dissolve the AI smoker shot over the first 0.4 s).

Run:  blender -b -P scene3_smoke_enters.py -- --render
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import dr3d_common as C  # noqa: E402

NAME = "scene3_smoke_enters"
args = C.parse_args()
scn = C.new_scene(NAME, 8.90, 17.76)
F0, F1 = scn.frame_start, scn.frame_end          # 267 .. 532
F_LIPS, F_3B, F_3C, F_3D = 330, 336, 405, 474
F_GLOW0, F_GLOW1 = C.fr(14.10), C.fr(14.60)      # 423, 438
F_TRACT = C.fr(15.90)                            # 477 "shwasan tantra"

C.world((0.003, 0.009, 0.011), 1.0)

# --------------------------------------------------------------------------
# Body and organs (patient faces -Y, feet at z=0, metres)
# --------------------------------------------------------------------------
glass, glass_fade = C.glass_skin_material("GlassSkin")
body = C.make_glass_human("GlassBody", glass, full_body=True)

LUNG_Z = 1.25
lung_root = C.empty("LungPair", (0, 0.012, LUNG_Z), 0.05)
lung_mat, lung_nodes = C.lung_material("Lung_S3", "healthy", haze_driver=True)
lung_nodes["haze_center"].parent = lung_root
C.set_in(lung_nodes["bsdf"], "Alpha", 0.38)     # translucent: tree visible inside
C.blended(lung_mat)
for side in "RL":
    C.make_lung("Lung_" + side, side, lung_mat).parent = lung_root

tree_mat, tree_nt, tree_b, tree_col = C.tissue_material(
    "BronchialTree", (0.86, 0.66, 0.6), (0.7, 0.5, 0.46), bump_scale=900)
# smoke haze creeping DOWN the tree: grey where world z > threshold
zc = C.texcoord(tree_nt, "Object")
zsep = tree_nt.nodes.new("ShaderNodeSeparateXYZ")
tree_nt.links.new(zc, zsep.inputs[0])
thr = tree_nt.nodes.new("ShaderNodeValue")
thr.name = "HazeZ"
thr.outputs[0].default_value = 0.2
dz = C.math_node(tree_nt, "SUBTRACT", zsep.outputs["Z"], thr.outputs[0])
hf, _ = C.map_range(tree_nt, dz, -0.01, 0.02, 0.0, 0.85)
hcol, _ = C.mix_color(tree_nt, hf, tree_col, (0.33, 0.3, 0.26))
tree_nt.links.new(hcol, C.sock(tree_b, "Base Color"))
tree, _ = C.make_trachea_bronchi("BronchialTree", tree_mat, top=0.002, depth=5)
tree.parent = lung_root

# --------------------------------------------------------------------------
# Airway (one continuous tube: lips -> mouth -> pharynx -> larynx -> trachea
# -> right main bronchus).  Exterior lead-in points are for camera + smoke.
# --------------------------------------------------------------------------
carina_w = Vector((0, 0.012, LUNG_Z)) + Vector((0, 0.01, 0.07))
rbron_w = carina_w + Vector((-0.5, 0.05, -0.86)).normalized() * 0.028
P_EXT = [(0, -0.17, 1.553), (0, -0.12, 1.551)]
P_AIR = [(0, -0.074, 1.548), (0, -0.045, 1.549), (0, -0.012, 1.546),
         (0, 0.014, 1.532), (0, 0.024, 1.505), (0, 0.02, 1.475),
         (0, 0.016, 1.45), (0, 0.016, 1.41), (0, 0.019, 1.37),
         tuple(carina_w + Vector((0, 0, 0.006))), tuple(rbron_w)]
path_all = C.Path(P_EXT + P_AIR)
path_air = C.Path(P_AIR)
L = path_air.length
s_phar = path_air.u_of_point((0, 0.014, 1.532)) * L
s_lar = path_air.u_of_point((0, 0.02, 1.475)) * L
s_tra = path_air.u_of_point((0, 0.016, 1.45)) * L
s_car = path_air.u_of_point(tuple(carina_w)) * L


def ellipse_r(a_vert, b_horiz, th):
    return (a_vert * b_horiz) / math.sqrt((b_horiz * math.cos(th)) ** 2 +
                                          (a_vert * math.sin(th)) ** 2)


def airway_radius(u, th, d):
    s = u * L
    w_mouth = C.smoothstep(s_phar + 0.01, s_phar - 0.01, s)
    w_tr = C.smoothstep(s_lar, s_tra, s)
    r_mouth = ellipse_r(0.011, 0.021, th)
    # tongue: floor bulge (theta ~ 0 is the floor at the start of the tube)
    thw = math.atan2(math.sin(th), math.cos(th))
    tongue = 1 - 0.42 * math.exp(-(thw / 0.95) ** 2) * C.smoothstep(0.0, 0.02, s) \
        * C.smoothstep(s_phar + 0.005, s_phar - 0.02, s)
    r_mouth *= tongue
    r_phar = 0.0125
    r = C.lerp(r_phar, r_mouth, w_mouth)
    # larynx narrowing with lateral vocal folds
    lar = math.exp(-((s - s_lar) / 0.006) ** 2)
    r *= 1 - 0.28 * lar
    r *= 1 - 0.38 * math.exp(-((s - s_lar) / 0.0025) ** 2) * abs(math.sin(thw)) ** 4
    # trachea + bronchus with C-shaped cartilage rings (none on the back wall)
    r_tr = C.lerp(0.0088, 0.0066, C.smoothstep(s_car - 0.01, s_car + 0.01, s))
    r = C.lerp(r, r_tr, w_tr)
    back = C.smoothstep(0.35, 0.75, d.y)          # posterior = membranous wall
    ring = max(0.0, math.sin(2 * math.pi * s / 0.0042)) ** 6
    r *= 1 + 0.07 * ring * w_tr * (1 - back)
    r *= 1 + 0.03 * C.noise.noise(Vector((s * 400, th * 2, 0)))
    return r


air_mat, air_nt, air_b, _ = C.tissue_material(
    "AirwayLining", (0.72, 0.27, 0.26), (0.45, 0.1, 0.1), wet=0.85,
    bump_scale=2500, bump_strength=0.18, sss_scale=0.002)
airway = C.make_tube("Airway", path_air, airway_radius, n_around=64,
                     n_along=900, mat=air_mat)

# --------------------------------------------------------------------------
# Smoke: a volume tube along the whole path, density masked by a moving
# chain of "smoke front" empties (deterministic, no simulation to bake).
# --------------------------------------------------------------------------
N_EXT = path_all.u_of_point(P_AIR[0])            # u where the lips are


def smoke_radius(u, th, d):
    s_air = (u - N_EXT) * path_all.length
    if s_air < 0:      # stream outside the lips
        return 0.006 + 0.008 * C.smoothstep(0, -0.08, s_air)
    return airway_radius(min(1.0, s_air / L), th, d) * 0.82


smoke_mat = bpy.data.materials.new("Smoke")
smoke_mat.use_nodes = True
snt = smoke_mat.node_tree
snt.nodes.clear()
s_out = snt.nodes.new("ShaderNodeOutputMaterial")
vol = snt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (0.58, 0.53, 0.44, 1)
snt.links.new(vol.outputs[0], s_out.inputs["Volume"])
wnoise = C.noise_tex(snt, 500.0, 4, 0.6, C.texcoord(snt, "Object"), w=0.0)
wnoise.name = "SmokeNoise"
dens_tex, _ = C.map_range(snt, wnoise.outputs["Fac"], 0.45, 0.72, 0.0, 1.0)

N_CHAIN = 12
chain = [C.empty(f"SmokeFront_{i:02d}", (0, 0, 0), 0.004) for i in range(N_CHAIN)]
mask = None
for e in chain:
    v = C.texcoord(snt, "Object", e)
    ln = snt.nodes.new("ShaderNodeVectorMath")
    ln.operation = 'LENGTH'
    snt.links.new(v, ln.inputs[0])
    m, _ = C.map_range(snt, ln.outputs["Value"], 0.024, 0.008)
    mask = m if mask is None else C.math_node(snt, "MAXIMUM", mask, m)
dens = C.math_node(snt, "MULTIPLY", dens_tex, mask)
dens = C.math_node(snt, "MULTIPLY", dens, 70.0)   # per-metre density (mm-scale)
snt.links.new(dens, vol.inputs["Density"])
smoke = C.make_tube("SmokeVolume", path_all, smoke_radius, n_around=24,
                    n_along=500, mat=smoke_mat, inward=False)
smoke.data.materials[0] = smoke_mat
C.key_socket(wnoise.inputs["W"], F0, 0.0)
C.key_socket(wnoise.inputs["W"], F1, 6.0)
C.set_interp(smoke_mat.node_tree, 'LINEAR')

# --------------------------------------------------------------------------
# Camera motion (one camera, baked per frame) + smoke-front motion
# --------------------------------------------------------------------------
cam = C.camera("Cam_3ABC", lens=24, clip_start=0.0004, clip_end=50,
               dof={"fstop": 16.0, "distance": 0.3})
u_lar_all = path_all.u_of_point((0, 0.02, 1.475))
u_car_all = path_all.u_of_point(tuple(carina_w))


def cam_u(f):
    """Camera position along path_all (3B/3C)."""
    keys = [(F_3B, 0.0), (F_3B + 20, N_EXT + 0.02), (F_3C, u_lar_all + 0.015),
            (F_3D, u_car_all - 0.05)]
    for (fa, ua), (fb, ub) in zip(keys, keys[1:]):
        if f <= fb:
            t = (f - fa) / (fb - fa)
            return C.lerp(ua, ub, t if fa > F_3B else C.ease_in_out(t) * 0.6 + t * 0.4)
    return keys[-1][1]


def cam_pos(f):
    if f < F_3B:      # 3A: arc from side profile to the front of the lips
        t = C.ease_in_out((f - F0) / (F_3B - F0))
        p0 = Vector((-0.34, -0.10, 1.60))
        p1 = Vector((-0.22, -0.32, 1.57))
        p2 = path_all.at(0.0)
        return p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t
    return path_all.at(cam_u(f))


def cam_target(f):
    if f < F_3B:
        t = C.ease_in_out((f - F0) / (F_3B - F0))
        return Vector((0, -0.03, 1.565)).lerp(path_all.at(0.1), t)
    return path_all.at(min(1.0, cam_u(f) + 0.06))


C.bake_camera(cam, range(F0, F_3D), cam_pos, cam_target)
for f in range(F0, F_3D):          # focus on what the camera looks at
    d = (cam_pos(f) - cam_target(f)).length if f < F_3B else 0.02
    cam.data.dof.focus_distance = max(0.004, d)
    cam.data.dof.keyframe_insert("focus_distance", frame=f)

# travelling "endoscope" light that rides with the camera
tl = C.light("TravelLight", 'POINT', (0, 0, 0), (0, 0, -1), power=0.002,
             kelvin=4500, size=0.002)
tl.parent = cam
tl.location = (0.0, 0.004, -0.006)


def lead_u(f):
    if f < F_LIPS:
        return C.lerp(0.0, N_EXT, C.smoothstep(F0 + 15, F_LIPS, f))
    if f < F_3B:
        return N_EXT + 0.01 * (f - F_LIPS) / (F_3B - F_LIPS)
    if f < F_3D:
        return min(1.0, max(N_EXT + 0.01, cam_u(f) + 0.07))
    return min(1.0, cam_u(F_3D) + 0.07 + 0.004 * (f - F_3D))


for i, e in enumerate(chain):
    C.bake_object_path(e, range(F0, F1 + 1),
                       lambda f, i=i: path_all.at(max(0.0, lead_u(f) - i * 0.03)))

# --------------------------------------------------------------------------
# "Thousands of harmful chemicals": tiny amber particles in the trachea that
# flare at 14.1-14.6 s, then settle to a dirty brown.
# --------------------------------------------------------------------------
pm = bpy.data.materials.new("ToxicParticles")
pm.use_nodes = True
pnt = pm.node_tree
pb = pnt.nodes.get("Principled BSDF")
C.set_in(pb, "Base Color", (0.25, 0.16, 0.07, 1))
C.set_in(pb, "Roughness", 0.5)
C.set_in(pb, ["Emission Color", "Emission"], (1.0, 0.55, 0.12, 1))
em_s = C.sock(pb, "Emission Strength")
C.key_socket(em_s, F0, 0.2)
C.key_socket(em_s, F_GLOW0 - 3, 0.3)
C.key_socket(em_s, F_GLOW0 + 4, 9.0)
C.key_socket(em_s, F_GLOW1, 6.0)
C.key_socket(em_s, F_GLOW1 + 10, 0.4)

rng = random.Random(7)
import bmesh  # noqa: E402
bm = bmesh.new()
u_lo = path_all.u_of_point((0, 0.016, 1.45))
for k in range(1800):
    u = rng.uniform(u_lo, u_car_all)
    c = path_all.at(u)
    T = path_all.tangent(u)
    n = T.orthogonal().normalized()
    import mathutils  # noqa: E402
    n = mathutils.Matrix.Rotation(rng.uniform(0, 6.283), 3, T) @ n
    p = c + n * 0.0065 * math.sqrt(rng.random())
    C.add_sphere(bm, p, rng.uniform(0.00008, 0.00022), 1)
particles = C.mesh_object("ToxicParticles", bm, pm)
C.key(particles, "location", F0, (0, 0, 0))
C.key(particles, "location", F1, (0, 0, -0.01))   # slow drift with the airflow
C.set_interp(particles, 'LINEAR')

# --------------------------------------------------------------------------
# 3D: second camera - out through the wall to a wide torso view, then push
# towards the right main bronchus.  Camera switch via timeline marker.
# --------------------------------------------------------------------------
cam2 = C.camera("Cam_3D", lens=35, clip_start=0.002, clip_end=50,
                dof={"fstop": 4.0, "distance": 0.7})
p_start = cam_pos(F_3D)
t_start = cam_target(F_3D)
p_wide = Vector((0.16, -0.78, 1.33))
t_wide = Vector((0.0, 0.0, 1.30))
F_WIDE = F_TRACT + 14
p_end = Vector((-0.035, -0.14, 1.30))
t_end = rbron_w


def c2_pos(f):
    if f <= F_WIDE:
        t = C.ease_in_out((f - F_3D) / (F_WIDE - F_3D))
        return p_start.lerp(p_wide, t)
    t = C.ease_in_out((f - F_WIDE) / (F1 - F_WIDE))
    return p_wide.lerp(p_end, t ** 1.6)


def c2_tgt(f):
    if f <= F_WIDE:
        t = C.ease_in_out((f - F_3D) / (F_WIDE - F_3D))
        return t_start.lerp(t_wide, t)
    t = C.ease_in_out((f - F_WIDE) / (F1 - F_WIDE))
    return t_wide.lerp(t_end, t)


C.bake_camera(cam2, range(F_3D, F1 + 1), c2_pos, c2_tgt)
for f in range(F_3D, F1 + 1):     # focus follows the subject
    cam2.data.dof.focus_distance = max(0.05, (c2_pos(f) - c2_tgt(f)).length)
    cam2.data.dof.keyframe_insert("focus_distance", frame=f)

m1 = scn.timeline_markers.new("3ABC", frame=F0)
m1.camera = cam
m2 = scn.timeline_markers.new("3D", frame=F_3D)
m2.camera = cam2
scn.camera = cam

# haze spreading branch by branch (tree: top -> down; lungs: from hilum out)
C.key_socket(thr.outputs[0], F_3D, 0.12)          # relative to the lung pair
C.key_socket(thr.outputs[0], F1, -0.14)
C.key_socket(lung_nodes["haze_radius"].outputs[0], F_3D + 8, 0.0)
C.key_socket(lung_nodes["haze_radius"].outputs[0], F1, 0.16)

# exterior lighting (3A and 3D)
C.light("Key", 'AREA', (-1.2, -1.4, 2.4), (0, 0, 1.4), 90, 4300, 0.8)
C.light("Rim", 'AREA', (1.0, 1.4, 2.0), (0, 0, 1.4), 160, 7500, 0.8,
        glossy=False)
C.light("Fill", 'AREA', (1.4, -1.0, 1.2), (0, 0, 1.3), 25, 6000, 2.0)

# the glass head should not hide the interior while the camera is inside it
# (the camera passes through the lips at ~frame 350): fade the shell slightly.
C.key_socket(glass_fade.inputs[0], F_3B + 8, 0.0)
C.key_socket(glass_fade.inputs[0], F_3B + 16, 0.6)
C.key_socket(glass_fade.inputs[0], F_3D, 0.6)
C.key_socket(glass_fade.inputs[0], F_3D + 12, 0.0)

C.report(NAME, scn)
C.finish(scn, args, NAME)
