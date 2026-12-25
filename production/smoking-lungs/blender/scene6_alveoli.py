"""
SCENE 6 - INFLAMMATION AND ALVEOLI DAMAGE
Master timeline 36.34 s - 44.72 s  (frames 1090 - 1341)

Narration: "Dheere-dheere phephdon mein soojan badhne lagti hai, aur unki
chhoti-chhoti vaayu thailiyaan, jinhein alveoli kehte hain, kshatigrast hone
lagti hain."

Shots (absolute frames):
  6A 1090-1178  travelling down a narrowing bronchiole; the wall turns deeper
                red and swells ("soojan" 1131); immune cells (macrophages)
                emerge from the wall and crawl over it
  6B 1179-1277  the tunnel opens into a cluster of HEALTHY alveoli wrapped in a
                capillary net; they inflate and recoil with breathing; a soft
                blue->red glow shows gas exchange ("alveoli" hero at 1251)
  6C 1278-1341  same orbit: ONE region of the cluster is damaged - walls between
                neighbouring sacs break down and merge into larger floppy spaces
                (emphysema), the capillary net there fades, and that region no
                longer springs back on exhale ("kshatigrast" 1287)

Run:  blender -b -P scene6_alveoli.py -- --render
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
import dr3d_common as C  # noqa: E402

NAME = "scene6_alveoli"
args = C.parse_args()
scn = C.new_scene(NAME, 36.34, 44.72)
F0, F1 = scn.frame_start, scn.frame_end      # 1090 .. 1341
F_SOOJAN = C.fr(37.7)                        # 1131
F_6B = C.fr(39.3)                            # 1179
F_ALV = C.fr(41.7)                           # 1251
F_6C = C.fr(42.6)                            # 1278
F_KSHATI = C.fr(42.9)                        # 1287
BREATH = 2.2 * C.FPS                         # frames per breath

C.world((0.003, 0.008, 0.01), 1.0)
rng = random.Random(6)

# --------------------------------------------------------------------------
# 6A  Bronchiole: narrowing tunnel with inflammation
# --------------------------------------------------------------------------
pts = [(0, -8, 0.6), (0.2, -5, 0.3), (-0.1, -2.5, 0.1), (0, 0, 0)]
path = C.Path(pts)


def bron_r(u, th, d):
    r = C.lerp(1.0, 0.38, C.smoothstep(0.0, 1.0, u))
    r *= 1 + 0.05 * C.noise.noise(Vector((u * 12, math.cos(th) * 1.5, math.sin(th) * 1.5)))
    r *= 1 + 0.012 * math.sin(th * 8 + u * 6)
    return r


bmat, bnt, bb, bcol = C.tissue_material(
    "Bronchiole", (0.68, 0.27, 0.25), (0.45, 0.12, 0.12), wet=0.6,
    bump_scale=10.0, bump_strength=0.3, sss_scale=0.05)
# blood vessels in the wall (dilate with inflammation)
vtc = C.texcoord(bnt, "Object")
vn = C.noise_tex(bnt, 1.4, 3, 0.5, vtc)
vw = bnt.nodes.new("ShaderNodeTexWave")
vw.wave_type = 'BANDS'
vw.inputs["Scale"].default_value = 1.6
vw.inputs["Distortion"].default_value = 9.0
vw.inputs["Detail"].default_value = 3.0
bnt.links.new(vtc, vw.inputs["Vector"])
vessel, vmap = C.map_range(bnt, vw.outputs["Fac"], 0.93, 0.99)
infl = bnt.nodes.new("ShaderNodeValue")
infl.name = "Inflammation"
infl.outputs[0].default_value = 0.0
red_wall, _ = C.mix_color(bnt, infl.outputs[0], bcol, (0.42, 0.05, 0.05))
vess_amt = C.math_node(bnt, "MULTIPLY", vessel, C.math_node(bnt, "MULTIPLY_ADD", infl.outputs[0], 0.7, 0.3))
wall2, _ = C.mix_color(bnt, vess_amt, red_wall, (0.32, 0.01, 0.02))
bnt.links.new(wall2, C.sock(bb, "Base Color"))
C.key_socket(infl.outputs[0], F_SOOJAN - 12, 0.0)
C.key_socket(infl.outputs[0], F_6B, 1.0)

N_AR, N_AL = 72, 420
tube = C.make_tube("Bronchiole", path, bron_r, n_around=N_AR, n_along=N_AL, mat=bmat)
tube.shape_key_add(name="Basis")
sw = tube.shape_key_add(name="Swelling")
for i in range(N_AL + 1):
    c = path.at(i / N_AL)
    for j in range(N_AR):
        idx = i * N_AR + j
        co = tube.data.vertices[idx].co
        bump_ = 1 + 0.12 * C.noise.noise(co * 1.7)
        sw.data[idx].co = c + (co - c) * (0.8 * bump_)
sw.value = 0.0
sw.keyframe_insert("value", frame=F_SOOJAN - 8)
sw.value = 0.9
sw.keyframe_insert("value", frame=F_6B + 5)

# immune cells crawling out of the wall
imm_mat, _, _ = C.principled("ImmuneCell", (0.9, 0.82, 0.75), rough=0.4, sss=0.7,
                             sss_scale=0.05, coat=0.3)
ctex = bpy.data.textures.new("Amoeboid", 'CLOUDS')
ctex.noise_scale = 0.35
for k in range(18):
    u = rng.uniform(0.35, 0.85)
    c = path.at(u)
    T = path.tangent(u)
    n = Matrix.Rotation(rng.uniform(0, 6.283), 3, T) @ T.orthogonal().normalized()
    r_here = bron_r(u, 0, n) * 0.86
    bm = bmesh.new()
    C.add_sphere(bm, (0, 0, 0), rng.uniform(0.07, 0.12), 3)
    cell = C.mesh_object(f"Macrophage_{k:02d}", bm, imm_mat)
    cell.scale = (1.3, 1.0, 0.7)
    dm = cell.modifiers.new("Wobble", 'DISPLACE')
    dm.texture = ctex
    dm.texture_coords = 'OBJECT'
    tco = C.empty(f"WobbleCtl_{k:02d}", (0, 0, 0), 0.02)
    dm.texture_coords_object = tco
    dm.strength = 0.05
    C.key(tco, "location", F0, (0, 0, 0))
    C.key(tco, "location", F1, (rng.uniform(1, 2), rng.uniform(1, 2), 0))
    C.set_interp(tco, 'LINEAR')
    t_in = rng.randint(F_SOOJAN - 5, F_SOOJAN + 30)
    start = c + n * r_here * 1.05
    crawl = T * rng.uniform(0.15, 0.35)
    for f, pos, sc in ((t_in, start, 0.01), (t_in + 18, start - n * 0.04, 1.0),
                       (F1, start - n * 0.04 + crawl, 1.0)):
        cell.location = pos
        cell.keyframe_insert("location", frame=f)
        cell.scale = Vector((1.3, 1.0, 0.7)) * sc
        cell.keyframe_insert("scale", frame=f)

# --------------------------------------------------------------------------
# 6B/6C  Alveolar cluster at the end of the bronchiole
# --------------------------------------------------------------------------
E = path.at(1.0)
dirv = path.tangent(1.0)
up = Vector((0, 0, 1))
ducts = []
for ang_z, ang_x in ((0, 0), (35, 15), (-35, -10), (10, -40)):
    d = Matrix.Rotation(math.radians(ang_z), 3, 'Z') @ Matrix.Rotation(math.radians(ang_x), 3, 'X') @ dirv
    ducts.append((E + dirv * 0.4, d.normalized(), 2.2))

centres = []
for (o, d, L) in ducts:
    perp = d.orthogonal().normalized()
    for k in range(70):
        t = rng.uniform(0.1, 1.0)
        ang = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.26, 0.34)
        rad_off = rng.uniform(0.38, 0.5)
        p = o + d * (t * L) + (Matrix.Rotation(ang, 3, d) @ perp) * rad_off
        if all((p - q).length > (r + rq) * 0.9 for q, rq in centres):
            centres.append((p, r))
    # terminal sac cluster
    end = o + d * L
    for k in range(30):
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        if v.dot(d) < -0.2:
            continue
        r = rng.uniform(0.27, 0.35)
        p = end + v * 0.42
        if all((p - q).length > (r + rq) * 0.9 for q, rq in centres):
            centres.append((p, r))

K = sum((p for p, _ in centres), Vector()) / len(centres)    # cluster centre
# damaged region: the sector facing the camera at the end of the orbit
dmg_dir = Vector((0.75, -0.35, 0.55)).normalized()
damaged = [(p, r) for p, r in centres if (p - K).normalized().dot(dmg_dir) > 0.62]
healthy = [(p, r) for p, r in centres if (p, r) not in damaged]
print(f"[dr3d] alveoli: {len(centres)} total, {len(damaged)} in the damaged region")

alv_mat, ant, ab = C.principled("AlveolusWall", (0.86, 0.48, 0.48), rough=0.35,
                                sss=0.6, sss_radius=(1.0, 0.4, 0.3),
                                sss_scale=0.08, transmission=0.25, coat=0.4)
dmg_mat, dnt, db = C.principled("AlveolusDamaged", (0.72, 0.55, 0.5), rough=0.45,
                                sss=0.4, sss_scale=0.08, transmission=0.35, coat=0.2)
# brown staining on damaged walls
dn = C.noise_tex(dnt, 3.0, 5, 0.6, C.texcoord(dnt, "Object"))
dc, _ = C.ramp(dnt, dn.outputs["Fac"], [(0.4, (0.36, 0.26, 0.2)), (0.65, (0.74, 0.56, 0.5))])
dnt.links.new(dc, C.sock(db, "Base Color"))


def capillary_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = C.texcoord(nt, "Object")
    vor = C.voronoi_tex(nt, 7.0, 'DISTANCE_TO_EDGE', tc)
    mask, _ = C.map_range(nt, vor.outputs["Distance"], 0.1, 0.045)
    fade = nt.nodes.new("ShaderNodeValue")
    fade.name = "NetVisible"
    fade.outputs[0].default_value = 1.0
    mask = C.math_node(nt, "MULTIPLY", mask, fade.outputs[0])
    vb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    C.set_in(vb, "Base Color", (0.5, 0.02, 0.03, 1))
    C.set_in(vb, "Roughness", 0.35)
    C.set_in(vb, ["Subsurface Weight", "Subsurface"], 0.4)
    C.set_in(vb, "Subsurface Scale", 0.02)
    # gas exchange: a travelling glow, blue (CO2-rich) -> red (oxygenated)
    gn = C.noise_tex(nt, 1.2, 2, 0.5, tc, w=0.0)
    gn.name = "ExchangeNoise"
    gcol, _ = C.ramp(nt, gn.outputs["Fac"], [(0.3, (0.2, 0.3, 0.9)), (0.42, (1.0, 0.1, 0.06))])
    nt.links.new(gcol, C.sock(vb, ["Emission Color", "Emission"]))
    glow = nt.nodes.new("ShaderNodeValue")
    glow.name = "Glow"
    glow.outputs[0].default_value = 0.0
    nt.links.new(glow.outputs[0], C.sock(vb, "Emission Strength"))
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mask, mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(vb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    C.blended(m)
    C.key_socket(gn.inputs["W"], F0, 0.0)
    C.key_socket(gn.inputs["W"], F1, 5.0)
    C.set_interp(nt, 'LINEAR', "W")
    return m, fade.outputs[0], glow.outputs[0]


cap_h, _, glow_h = capillary_material("CapillaryNet")
cap_d, vis_d, glow_d = capillary_material("CapillaryNetDamaged")
for g in (glow_h, glow_d):
    C.key_socket(g, F_6B - 5, 0.0)
    C.key_socket(g, F_ALV - 15, 0.6)
C.key_socket(vis_d, F_KSHATI, 1.0)
C.key_socket(vis_d, F1 - 10, 0.0)
C.key_socket(glow_d, F_KSHATI, 0.6)
C.key_socket(glow_d, F1 - 15, 0.0)

breath_h = C.empty("Breath_Healthy", tuple(K), 0.3)
breath_d = C.empty("Breath_Damaged", tuple(K), 0.3)


def build(name, items, mat, scale=1.0, parent=None, subdiv=3):
    bm = bmesh.new()
    for p, r in items:
        C.add_sphere(bm, p - K, r * scale, subdiv)
    o = C.mesh_object(name, bm, mat)
    o.parent = parent
    return o


alv_h = build("Alveoli_Healthy", healthy, alv_mat, parent=breath_h)
caps_h = build("Capillaries_Healthy", healthy, cap_h, 1.045, breath_h, 3)
alv_d_sep = build("Alveoli_DamagedRegion_Before", damaged, alv_mat, parent=breath_d)
caps_d = build("Capillaries_DamagedRegion", damaged, cap_d, 1.045, breath_d, 3)

# ducts (thin membrane tubes)
duct_mat, _, _, _ = C.tissue_material("Duct", (0.82, 0.45, 0.45), (0.6, 0.3, 0.3),
                                      wet=0.4, bump_scale=8, sss_scale=0.06)
bm = bmesh.new()
for (o, d, L) in ducts:
    C.cone_segment(bm, o - K, o - K + d * L, 0.24, 0.2, 20)
C.cone_segment(bm, E - K - dirv * 0.05, E - K + dirv * 0.45, 0.38, 0.26, 24)
duct_obj = C.mesh_object("AlveolarDucts", bm, duct_mat)
duct_obj.parent = breath_h

# damaged region as metaballs: same sacs, then they merge into large spaces
mball = bpy.data.metaballs.new("EmphysemaMB")
mball.resolution = 0.04
mball.render_resolution = 0.02
mball.threshold = 0.6
mb_obj = C.link(bpy.data.objects.new("Alveoli_DamagedRegion_Merging", mball))
mball.materials.append(dmg_mat)
mb_obj.parent = breath_d
for p, r in damaged:
    e = mball.elements.new()
    e.type = 'BALL'
    e.co = p - K
    e.radius = r / C._MB_K * 0.98
    e.stiffness = 2.0
    e.keyframe_insert("radius", frame=F_KSHATI)
    e.radius = r / C._MB_K * rng.uniform(1.12, 1.24)
    e.keyframe_insert("radius", frame=F1 - 4)
C.hide_between(alv_d_sep, None, F_6C + 6)
C.hide_between(mb_obj, F_6C + 6)

# breathing: inflate / recoil.  Damaged region: weaker, sags, no recoil.
f = F0
while f <= F1 + BREATH:
    for frac, sh, sd in ((0.0, 1.0, 1.0), (0.5, 1.07, 1.07)):
        ff = int(f + frac * BREATH)
        breath_h.scale = (sh,) * 3
        breath_h.keyframe_insert("scale", frame=ff)
        if ff < F_KSHATI:
            breath_d.scale = (sd,) * 3
        else:
            breath_d.scale = (1.03 + (0.01 if frac else 0.0), 1.03, 0.96 + (0.01 if frac else 0.0))
        breath_d.keyframe_insert("scale", frame=ff)
    f += BREATH

# --------------------------------------------------------------------------
# Camera: down the bronchiole, out into the cluster, slow orbit
# --------------------------------------------------------------------------
cam = C.camera("Cam_6", lens=24, clip_start=0.005, clip_end=100,
               dof={"fstop": 5.6, "distance": 2.0})
F_EXIT = F_6B + 22
orb_r, orb_h = 4.6, 1.1
a_start = math.atan2((E - K).y, (E - K).x) + math.radians(25)
a_end = math.atan2(dmg_dir.y, dmg_dir.x) - math.radians(5)


def orbit(f):
    t = C.ease_in_out((f - F_EXIT) / (F1 - F_EXIT))
    a = C.lerp(a_start, a_end, t)
    return K + Vector((math.cos(a) * orb_r, math.sin(a) * orb_r, C.lerp(orb_h, orb_h * 1.4, t)))


def cpos(f):
    if f < F_6B:
        t = (f - F0) / (F_6B - F0)
        return path.at(C.lerp(0.02, 0.9, t))
    if f < F_EXIT:
        t = C.ease_in_out((f - F_6B) / (F_EXIT - F_6B))
        a = path.at(0.9)
        b = orbit(F_EXIT)
        mid = E + dirv * 0.2 + Vector((0, 0, 1.2))
        return a * (1 - t) ** 2 + mid * 2 * t * (1 - t) + b * t * t
    return orbit(f)


def ctgt(f):
    if f < F_6B:
        t = (f - F0) / (F_6B - F0)
        return path.at(min(1.0, C.lerp(0.02, 0.9, t) + 0.12))
    if f < F_EXIT:
        t = C.ease_in_out((f - F_6B) / (F_EXIT - F_6B))
        return E.lerp(K, t)
    return K


C.bake_camera(cam, range(F0, F1 + 1), cpos, ctgt)
for f in range(F0, F1 + 1):
    cam.data.dof.focus_distance = max(0.3, (cpos(f) - ctgt(f)).length)
    cam.data.dof.keyframe_insert("focus_distance", frame=f)

tl = C.light("TravelLight", 'POINT', (0, 0, 0), (0, 0, -1), 35, 4600, 0.2)
tl.parent = cam
tl.location = (0, 0.15, 0.05)
C.key(tl.data, "energy", F_6B, 35)
C.key(tl.data, "energy", F_EXIT, 4)
fg = C.light("FrontGlow", 'POINT', (0, 0, 0), (0, 0, -1), 16, 5200, 0.3)
C.bake_object_path(fg, range(F0, F_6B + 1),
                   lambda f: path.at(min(1.0, C.lerp(0.02, 0.9, (f - F0) / (F_6B - F0)) + 0.25)))
C.key(fg.data, "energy", F_6B, 16)
C.key(fg.data, "energy", F_6B + 10, 0)
C.light("Key", 'AREA', tuple(K + Vector((-4, -5, 6))), tuple(K), 900, 5000, 3)
C.light("Rim", 'AREA', tuple(K + Vector((5, 5, 2))), tuple(K), 700, 8000, 2.5)
C.light("Under", 'AREA', tuple(K + Vector((0, -3, -4))), tuple(K), 120, 9000, 3)

C.report(NAME, scn)
C.finish(scn, args, NAME)
