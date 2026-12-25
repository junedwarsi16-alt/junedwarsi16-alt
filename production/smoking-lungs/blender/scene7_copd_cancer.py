"""
SCENE 7 - COPD AND LUNG CANCER ("The Three Plinths")
Master timeline 44.72 s - 51.72 s  (frames 1342 - 1551)

Narration: "Isi wajah se dhoomrapaan karne se COPD aur phephdon ke cancer
jaisi gambhir beemaariyon ka khatra badh jaata hai."

Shots (absolute frames), one continuous camera move:
  7A 1342-1397  pull back from lung tissue to Plinth A: HEALTHY lungs,
                pink, breathing evenly
  7B 1398-1454  lateral dolly to Plinth B ("COPD" 1398): EMPHYSEMA lungs,
                over-inflated, pale, grey-brown blotches, enlarged air spaces,
                bullae; shallow breathing that never fully deflates
  7C 1455-1551  dolly to Plinth C ("cancer" 1455): mostly normal lungs with an
                irregular grey-white mass in the right upper lobe; a cut-away
                window opens and the camera pushes in on abnormally dividing
                cells. From 1512 ("khatra badh jaata hai") an amber warning
                light rises behind ALL plinths = increased RISK, not certainty.

Run:  blender -b -P scene7_copd_cancer.py -- --render
"""
import os
import sys
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import dr3d_common as C  # noqa: E402

NAME = "scene7_copd_cancer"
args = C.parse_args()
scn = C.new_scene(NAME, 44.72, 51.72)
F0, F1 = scn.frame_start, scn.frame_end      # 1342 .. 1551
F_COPD = C.fr(46.6)                          # 1398
F_CANCER = C.fr(48.5)                        # 1455
F_RISK = C.fr(50.4)                          # 1512
F_RISK_END = C.fr(51.4)                      # 1542

world, bg = C.world((0.004, 0.008, 0.01), 1.0)
rng = random.Random(7)

PLINTHS = [Vector((0.0, 0.0, 0.0)), Vector((1.5, 0.7, 0.0)), Vector((3.0, 1.4, 0.0))]
LUNG_H = 1.06        # height of the lung pair centre above the floor

# --------------------------------------------------------------------------
# Gallery: floor, plinths with glowing rims
# --------------------------------------------------------------------------
floor_mat, _, _ = C.principled("Floor", (0.012, 0.016, 0.018), rough=0.25, specular=0.6)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=20)
C.mesh_object("Floor", bm, floor_mat, smooth=False)

pl_mat, _, _ = C.principled("Plinth", (0.015, 0.018, 0.02), rough=0.7, specular=0.3)
rim_mat, rim_em = C.emission_material("PlinthRim", (0.55, 0.8, 1.0), 4.0)
for k, color in ((F_RISK - 4, (0.55, 0.8, 1.0)), (F_RISK_END, (1.0, 0.45, 0.08))):
    rim_em.inputs["Color"].default_value = (*color, 1)
    rim_em.inputs["Color"].keyframe_insert("default_value", frame=k)
for P in PLINTHS:
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=0.2,
                          radius2=0.2, depth=0.86)
    o = C.mesh_object("Plinth", bm, pl_mat)
    o.location = P + Vector((0, 0, 0.43))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=0.202,
                          radius2=0.202, depth=0.012)
    r = C.mesh_object("PlinthRim", bm, rim_mat)
    r.location = P + Vector((0, 0, 0.855))

# --------------------------------------------------------------------------
# Lung pairs
# --------------------------------------------------------------------------
cart_mat, _, _, _ = C.tissue_material("Cartilage", (0.86, 0.7, 0.64), (0.7, 0.52, 0.48),
                                      wet=0.4, bump_scale=200, sss_scale=0.01)


def lung_pair(idx, variant, inflate=1.0, seed=1):
    P = PLINTHS[idx]
    root = C.empty(f"Lungs_{'ABC'[idx]}", P + Vector((0, 0, LUNG_H)), 0.1)
    mat, nodes = C.lung_material(f"Lung_{'ABC'[idx]}", variant)
    lungs = []
    for side in "RL":
        lo = C.make_lung(f"Lung_{'ABC'[idx]}_{side}", side, mat, inflate=inflate,
                         rng_seed=seed)
        lo.parent = root
        lungs.append(lo)
    tr, segs = C.make_trachea_bronchi(f"Trachea_{'ABC'[idx]}", cart_mat, top=0.13,
                                      seed=seed + 2)
    tr.parent = root
    return root, mat, nodes, lungs


rootA, matA, nodesA, _ = lung_pair(0, "healthy", 1.0, 1)
rootB, matB, nodesB, lungsB = lung_pair(1, "emphysema", 1.12, 2)
rootC, matC, nodesC, lungsC = lung_pair(2, "healthy", 1.0, 3)

# bullae (blister-like air spaces) on the emphysema lungs
bul_mat, _, _ = C.principled("Bulla", (0.85, 0.78, 0.72), rough=0.2,
                             transmission=0.5, alpha=0.75, sss=0.3, sss_scale=0.01)
bpy.context.view_layer.update()
bm = bmesh.new()
for lo in lungsB:
    me = lo.data
    cand = [v for v in me.vertices if v.co.z > 0.04 or (v.co.z > -0.02 and rng.random() < 0.05)]
    for v in rng.sample(cand, 7):
        p = lo.matrix_local @ v.co
        n = (lo.matrix_local.to_3x3() @ v.normal).normalized()
        r = rng.uniform(0.006, 0.014)
        C.add_sphere(bm, p + n * r * 0.4, r, 2)
bul = C.mesh_object("Bullae", bm, bul_mat)
bul.parent = rootB

# tumour: irregular grey-white mass in the right upper lobe of C
TUM_LOCAL = Vector((-0.07, -0.012, 0.055))
tum_mat, tnt, tb = C.principled("Tumour", (0.78, 0.74, 0.68), rough=0.6, sss=0.3,
                                sss_scale=0.008)
tn = C.noise_tex(tnt, 160, 6, 0.7, C.texcoord(tnt, "Object"))
tnt.links.new(C.bump(tnt, tn.outputs["Fac"], 0.5, 0.002), C.sock(tb, "Normal"))
tc_, _ = C.ramp(tnt, tn.outputs["Fac"], [(0.35, (0.55, 0.5, 0.46)), (0.7, (0.85, 0.8, 0.74))])
tnt.links.new(tc_, C.sock(tb, "Base Color"))
bm = bmesh.new()
verts = C.add_sphere(bm, (0, 0, 0), 0.022, 4)
for v in verts:
    n = v.co.normalized()
    v.co += n * (0.009 * C.noise.noise(v.co * 90) + 0.004 * C.noise.noise(v.co * 260))
tumour = C.mesh_object("Tumour", bm, tum_mat)
tumour.parent = rootC
tumour.location = TUM_LOCAL

# abnormal cells: crowded, irregular, "dividing" (pulsing scale)
cell_mat, cnt, cb = C.principled("AbnormalCells", (0.8, 0.62, 0.62), rough=0.4,
                                 sss=0.6, sss_scale=0.004, coat=0.3)
nucl = C.voronoi_tex(cnt, 900, 'F1', C.texcoord(cnt, "Object"))
nm, _ = C.map_range(cnt, nucl.outputs["Distance"], 0.12, 0.05)
ncol, _ = C.mix_color(cnt, nm, (0.82, 0.6, 0.62), (0.3, 0.1, 0.32))
cnt.links.new(ncol, C.sock(cb, "Base Color"))
cells_root = C.empty("CellCluster", (0, 0, 0), 0.01)
cells_root.parent = tumour
for k in range(46):
    d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
    if d.dot(Vector((0.2, -1, 0.3)).normalized()) < 0.2:
        continue    # cluster on the side facing the camera
    bm = bmesh.new()
    vs = C.add_sphere(bm, (0, 0, 0), 1.0, 2)
    for v in vs:
        v.co += v.co.normalized() * 0.25 * C.noise.noise(v.co * 2.0 + Vector((k, 0, 0)))
    o = C.mesh_object(f"Cell_{k:02d}", bm, cell_mat)
    o.parent = cells_root
    o.location = d * rng.uniform(0.024, 0.03)
    base = rng.uniform(0.0025, 0.0045)
    o.scale = (base * rng.uniform(0.8, 1.3), base, base * rng.uniform(0.7, 1.1))
    t0 = rng.randint(F_CANCER, F1)
    sc0 = o.scale.copy()
    for f, m in ((F0, 1.0), (t0, 1.0), (t0 + 8, 1.35), (t0 + 14, 1.0)):
        o.scale = sc0 * m
        o.keyframe_insert("scale", frame=min(f, F1 + 20))
C.hide_between(cells_root, F_CANCER)
for ch in cells_root.children:
    C.hide_between(ch, F_CANCER)

# cut-away window on lung C: alpha hole around the tumour that opens up
win_ctl = C.empty("CutawayCentre", (0, 0, 0), 0.02)
win_ctl.parent = rootC
win_ctl.location = TUM_LOCAL + Vector((0, -0.05, 0.0))
nt = matC.node_tree
dvec = C.texcoord(nt, "Object", win_ctl)
ln = nt.nodes.new("ShaderNodeVectorMath")
ln.operation = 'LENGTH'
nt.links.new(dvec, ln.inputs[0])
rad = nt.nodes.new("ShaderNodeValue")
rad.name = "WindowRadius"
rad.outputs[0].default_value = 0.0
alpha = C.math_node(nt, "SUBTRACT", ln.outputs["Value"], rad.outputs[0])
alpha, _ = C.map_range(nt, alpha, -0.004, 0.004, 0.0, 1.0)
nt.links.new(alpha, C.sock(nodesC["bsdf"], "Alpha"))
C.blended(matC)
C.key_socket(rad.outputs[0], F_CANCER + 18, 0.0)
C.key_socket(rad.outputs[0], F_CANCER + 45, 0.055)

# --------------------------------------------------------------------------
# Breathing
# --------------------------------------------------------------------------
def breathe(root, amp, base=1.0, period=3.0, floor_=0.0):
    f = F0 - 30
    per = period * C.FPS
    while f < F1 + per:
        for frac, s in ((0.0, base + floor_ * amp), (0.5, base + amp)):
            root.scale = (s, s, s * 1.0)
            root.keyframe_insert("scale", frame=int(f + frac * per))
        f += per


breathe(rootA, 0.04)
breathe(rootB, 0.012, base=1.0, period=2.0, floor_=0.6)     # shallow, stays inflated
breathe(rootC, 0.035, period=3.2)

# --------------------------------------------------------------------------
# Camera: pull-out -> A, dolly -> B, dolly -> C, push into the tumour
# --------------------------------------------------------------------------
cam = C.camera("Cam_7", lens=50, clip_start=0.002, clip_end=100,
               dof={"fstop": 2.8, "distance": 1.2})
view = Vector((0.06, -0.86, 0.03))       # camera offset from a lung-pair centre


def centre(i):
    return PLINTHS[i] + Vector((0, 0, LUNG_H))


tum_world = centre(2) + TUM_LOCAL
keys = [
    (F0, centre(0) + Vector((-0.05, -0.09, 0.03)), centre(0) + Vector((-0.06, 0, 0.02))),
    (F0 + 33, centre(0) + view, centre(0)),
    (F_COPD - 2, centre(0) + view + Vector((0.03, 0, 0)), centre(0)),
    (F_COPD + 24, centre(1) + view, centre(1)),
    (F_CANCER - 2, centre(1) + view + Vector((0.03, 0, 0)), centre(1)),
    (F_CANCER + 24, centre(2) + view, centre(2)),
    (F_CANCER + 40, centre(2) + view * 0.85, centre(2) + TUM_LOCAL * 0.5),
    (F1, tum_world + Vector((0.02, -0.16, 0.02)), tum_world),
]


def interp(f, which):
    for (fa, pa, ta), (fb, pb, tb) in zip(keys, keys[1:]):
        if f <= fb:
            t = C.ease_in_out((f - fa) / (fb - fa))
            return (pa.lerp(pb, t), ta.lerp(tb, t))[which]
    return (keys[-1][1], keys[-1][2])[which]


C.bake_camera(cam, range(F0, F1 + 1), lambda f: interp(f, 0), lambda f: interp(f, 1))
for f in range(F0, F1 + 1):
    cam.data.dof.focus_distance = (interp(f, 0) - interp(f, 1)).length
    cam.data.dof.keyframe_insert("focus_distance", frame=f)

# --------------------------------------------------------------------------
# Lighting + amber "risk" pulse behind all plinths
# --------------------------------------------------------------------------
for i, P in enumerate(PLINTHS):
    c = P + Vector((0, 0, LUNG_H))
    C.light(f"Top_{i}", 'AREA', tuple(c + Vector((-0.4, -0.5, 1.4))), tuple(c), 60, 5200, 0.7)
    C.light(f"Rim_{i}", 'AREA', tuple(c + Vector((0.6, 0.9, 0.4))), tuple(c), 45, 8000, 0.5)
risk = C.light("RiskGlow", 'AREA', (1.5, 3.5, 1.6), (1.5, 0.7, 1.1), 0, 2000, 6.0,
               color=(1.0, 0.42, 0.08))
for f, e in ((F_RISK - 2, 0), (F_RISK + 8, 220), (F_RISK + 16, 140), (F_RISK + 24, 320),
             (F_RISK_END, 260), (F1, 380)):
    C.key(risk.data, "energy", f, e)
bg_in = bg.inputs["Color"]
for f, col in ((F_RISK - 2, (0.004, 0.008, 0.01)), (F1, (0.03, 0.012, 0.004))):
    C.key_socket(bg_in, f, (*col, 1))

C.report(NAME, scn)
C.finish(scn, args, NAME)
