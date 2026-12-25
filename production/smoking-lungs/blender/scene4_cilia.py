"""
SCENE 4 - DAMAGE TO THE PROTECTIVE LINING AND CILIA
Master timeline 17.76 s - 30.12 s  (frames 533 - 903)

Narration: "Ye chemicals phephdon ki suraksha karne waali parat ko nuksaan
pahunchaate hain, aur unke andar maujood chhote-chhote baalon jaisi
sanrachnaaon, jinhein cilia kehte hain, unki kaaryakshamta ko kamzor kar
dete hain."

Shots (absolute frames):
  4A 533-659  macro glide over the airway lining; amber-brown particles land;
              the lining dulls and gets irritated ("nuksaan" at 627)
  4B 660-806  "powers of ten" plunge to cell scale, then a slow orbit over a
              carpet of healthy cilia beating in coordinated (metachronal)
              waves that carry the mucus layer ("cilia" hero at 783)
  4C 807-903  SAME camera position: particles rain down, the waves lose
              rhythm, cilia slow, bend, shorten, some lie flat; the mucus stops
              ("kamzor" at 861)

All cilia motion is Geometry Nodes driven by keyed inputs - no simulation,
nothing to bake, every frame renders independently (render-farm safe).

Scale note: the beat is slowed for the eye (2 beats/s healthy instead of the
real 10-15/s), otherwise it would strobe at 30 fps.

Run:  blender -b -P scene4_cilia.py -- --render
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import dr3d_common as C  # noqa: E402

NAME = "scene4_cilia"
args = C.parse_args()
scn = C.new_scene(NAME, 17.76, 30.12)
F0, F1 = scn.frame_start, scn.frame_end      # 533 .. 903
F_PARAT0, F_PARAT1 = C.fr(19.4), C.fr(20.4)  # 582, 612 lining revealed
F_NUKSAAN = C.fr(20.9)                       # 627
F_4B = C.fr(22.0)                            # 660
F_PLUNGE_END = F_4B + 40
F_CILIA = C.fr(26.1)                         # 783
F_4C = C.fr(26.9)                            # 807
F_KAMZOR = C.fr(28.7)                        # 861

C.world((0.004, 0.01, 0.012), 1.0)

H_CIL = 0.010          # cilium length (scene units)
R_PATCH = 0.17         # radius of the cilia carpet

# --------------------------------------------------------------------------
# 1. Airway lining (macro): large folded surface, flat near the origin where
#    the cilia carpet sits.
# --------------------------------------------------------------------------
lin_mat, lnt, lb, lcol = C.tissue_material(
    "Lining", (0.78, 0.36, 0.34), (0.55, 0.2, 0.2), wet=0.9,
    bump_scale=14.0, bump_strength=0.35, sss_scale=0.02)
# damage: irritated, dull, darker blotches that grow after "nuksaan"
tc = C.texcoord(lnt, "Object")
dn = C.noise_tex(lnt, 2.2, 6, 0.6, tc)
dmg, dmg_node = C.map_range(lnt, dn.outputs["Fac"], 1.2, 1.3)
dmg_node.name = "DamageMask"
irrit = (0.42, 0.12, 0.1)
dcol, _ = C.mix_color(lnt, dmg, lcol, irrit)
lnt.links.new(dcol, C.sock(lb, "Base Color"))
rough = C.math_node(lnt, "MULTIPLY_ADD", dmg, 0.35, 0.3)
lnt.links.new(rough, C.sock(lb, "Roughness"))
coat = C.math_node(lnt, "MULTIPLY_ADD", dmg, -0.7, 0.9)
lnt.links.new(coat, C.sock(lb, ["Coat Weight"][0]))
fmin = dmg_node.inputs["From Min"]
fmax = dmg_node.inputs["From Max"]
C.key_socket(fmin, F_NUKSAAN - 6, 1.2)
C.key_socket(fmax, F_NUKSAAN - 6, 1.3)
C.key_socket(fmin, F_4B + 10, 0.52)
C.key_socket(fmax, F_4B + 10, 0.64)

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=260, y_segments=360, size=1.0)
for v in bm.verts:
    v.co.x *= 4.0
    v.co.y *= 5.5
lining = C.mesh_object("Lining", bm, lin_mat)
lining.location = (-1.0, 1.0, 0)
vg = lining.vertex_groups.new(name="folds")
for v in lining.data.vertices:
    w = lining.matrix_world @ v.co
    vg.add([v.index], C.smoothstep(0.25, 0.9, Vector((w.x, w.y)).length), 'REPLACE')
tex = bpy.data.textures.new("Folds", 'CLOUDS')
tex.noise_scale = 0.9
tex.noise_depth = 3
disp = lining.modifiers.new("Folds", 'DISPLACE')
disp.texture = tex
disp.texture_coords = 'GLOBAL'
disp.strength = 0.22
disp.mid_level = 0.5
disp.vertex_group = "folds"

# --------------------------------------------------------------------------
# 2. Cell surface under the cilia (columnar epithelium tops)
# --------------------------------------------------------------------------
cell_mat, cnt, cb = C.principled("CellTops", (0.7, 0.38, 0.36), rough=0.45,
                                 sss=0.5, sss_scale=0.004)
cv = C.voronoi_tex(cnt, 120.0, 'DISTANCE_TO_EDGE', C.texcoord(cnt, "Object"))
edge, _ = C.map_range(cnt, cv.outputs["Distance"], 0.0, 0.08)
cnt.links.new(C.bump(cnt, edge, 0.6, 0.002), C.sock(cb, "Normal"))
ccol, _ = C.mix_color(cnt, edge, (0.4, 0.14, 0.14), (0.72, 0.4, 0.37))
cnt.links.new(ccol, C.sock(cb, "Base Color"))
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, radius=R_PATCH + 0.06, segments=96)
cells = C.mesh_object("CellTops", bm, cell_mat)
cells.location.z = 0.0004

# --------------------------------------------------------------------------
# 3. Cilia carpet (Geometry Nodes)
# --------------------------------------------------------------------------
cil_mat, _, _ = C.principled("Cilia", (0.86, 0.6, 0.55), rough=0.35, sss=0.45,
                             sss_scale=0.002, coat=0.3)

gn = C.GN("CiliaCarpet")
g_phase = gn.add_input("Phase", default=0.0)
g_act = gn.add_input("Activity", default=1.0)
g_dis = gn.add_input("Disorder", default=0.0)
g_flat = gn.add_input("Flatten", default=0.0)
g_short = gn.add_input("Shorten", default=0.0)

dist = gn.node("GeometryNodeDistributePointsOnFaces", distribute_method='RANDOM')
gn.links.new(gn.geo_in(), dist.inputs["Mesh"])
C.sock(dist, "Density").default_value = 1.0 / (0.0016 ** 2)
C.sock(dist, "Seed").default_value = 4
pts = dist.outputs["Points"]
pos = gn.node("GeometryNodeInputPosition").outputs[0]
px = gn.sep(pos)
rr = gn.vmath('LENGTH', gn.xyz(px[0], px[1], 0.0))
fall = gn.math("SMOOTH_MIN", 1.0, gn.math("DIVIDE", gn.math("SUBTRACT", R_PATCH, rr), 0.05), 0.0)
cull = gn.math("GREATER_THAN", gn.rand(0, 1, 11), fall)
dele = gn.node("GeometryNodeDeleteGeometry", domain='POINT')
gn.links.new(pts, dele.inputs["Geometry"])
gn.links.new(cull, dele.inputs["Selection"])
pts = dele.outputs[0]
pts = gn.store(pts, "rnd", gn.rand(0, 1, 1))
pts = gn.store(pts, "rnd2", gn.rand(0, 1, 2))
pts = gn.store(pts, "rnd3", gn.rand(0, 1, 3))
pts = gn.store(pts, "bx", px[0])
pts = gn.store(pts, "lenk", gn.rand(0.85, 1.1, 5))

line = gn.node("GeometryNodeCurvePrimitiveLine")
line.inputs["End"].default_value = (0, 0, H_CIL)
res = gn.node("GeometryNodeResampleCurve")
gn.links.new(line.outputs[0], res.inputs["Curve"])
C.sock(res, "Count").default_value = 9
circ = gn.node("GeometryNodeCurvePrimitiveCircle")
C.sock(circ, "Resolution").default_value = 6
C.sock(circ, "Radius").default_value = 0.00028
c2m = gn.node("GeometryNodeCurveToMesh")
gn.links.new(res.outputs[0], c2m.inputs["Curve"])
gn.links.new(circ.outputs[0], c2m.inputs["Profile Curve"])
c2m.inputs["Fill Caps"].default_value = True

inst = gn.node("GeometryNodeInstanceOnPoints")
gn.links.new(pts, inst.inputs["Points"])
gn.links.new(c2m.outputs[0], inst.inputs["Instance"])
real = gn.node("GeometryNodeRealizeInstances")
gn.links.new(inst.outputs[0], real.inputs["Geometry"])
geo = real.outputs[0]

# deformation per vertex
P = gn.node("GeometryNodeInputPosition").outputs[0]
Ps = gn.sep(P)
rnd, rnd2, rnd3 = gn.attr("rnd"), gn.attr("rnd2"), gn.attr("rnd3")
bx, lenk = gn.attr("bx"), gn.attr("lenk")
# shorter cilia after damage: scale height
shrink = gn.math("SUBTRACT", 1.0, gn.math("MULTIPLY", g_short, rnd3))
z = gn.math("MULTIPLY", gn.math("MULTIPLY", Ps[2], shrink), lenk)
h = gn.math("DIVIDE", z, H_CIL)
h2 = gn.math("MULTIPLY", h, h)
# metachronal wave: phase travels along x (wavelength ~3 cilia lengths)
k = 2 * math.pi / (H_CIL * 3.2)
arg = gn.math("SUBTRACT", g_phase, gn.math("MULTIPLY", bx, k))
arg = gn.math("ADD", arg, gn.math("MULTIPLY", gn.math("MULTIPLY", rnd, 6.283), g_dis))
s1 = gn.math("SINE", arg)
s2 = gn.math("MULTIPLY", gn.math("SINE", gn.math("MULTIPLY", arg, 2.0)), 0.3)
bend = gn.math("ADD", s1, s2)                     # asymmetric effective stroke
amp = gn.math("MULTIPLY", g_act, H_CIL * 0.55)
dx = gn.math("MULTIPLY", gn.math("MULTIPLY", bend, amp), h2)
dz_w = gn.math("MULTIPLY", gn.math("MULTIPLY", gn.math("ABSOLUTE", bend), amp), gn.math("MULTIPLY", h2, -0.35))
# flattened cilia (fraction = Flatten)
lie = gn.math("SMOOTH_MAX", 0.0, gn.math("DIVIDE", gn.math("SUBTRACT", g_flat, rnd2), 0.05), 0.0)
lie = gn.math("MINIMUM", lie, 1.0)
sgn = gn.math("SUBTRACT", gn.math("MULTIPLY", gn.math("ROUND", rnd3), 2.0), 1.0)
lie_x = gn.math("MULTIPLY", gn.math("MULTIPLY", lie, gn.math("POWER", h, 1.3)), gn.math("MULTIPLY", sgn, H_CIL * 0.75))
lie_z = gn.math("MULTIPLY", gn.math("MULTIPLY", lie, h2), -H_CIL * 0.62)
ox = gn.math("ADD", dx, lie_x)
oz = gn.math("ADD", gn.math("ADD", dz_w, lie_z), gn.math("SUBTRACT", z, Ps[2]))
setp = gn.node("GeometryNodeSetPosition")
gn.links.new(geo, setp.inputs["Geometry"])
gn.links.new(gn.xyz(ox, gn.math("MULTIPLY", gn.math("MULTIPLY", s1, amp), gn.math("MULTIPLY", h2, 0.15)), oz), setp.inputs["Offset"])
geo = gn.smooth(gn.set_material(setp.outputs[0], cil_mat))
gn.output(geo)

bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, radius=R_PATCH, segments=64)
bmesh.ops.triangulate(bm, faces=bm.faces)
carpet = C.mesh_object("CiliaCarpet", bm, None)
cmod = C.gn_modifier(carpet, gn)

# beat timing: healthy 2.0 beats/s -> fades to 0.15 after "kamzor"
def beat_rate(f):
    if f < F_4C + 8:
        return 2.0
    return C.lerp(2.0, 0.15, C.smoothstep(F_4C + 8, F_KAMZOR + 6, f))


phase = C.phase_from_rate(F0, F1, beat_rate)
for f in range(F0, F1 + 1):
    C.key_gn(carpet, cmod, gn, "Phase", f, phase[f])
for f, act, dis, flat, short in ((F_4C + 6, 1.0, 0.0, 0.0, 0.0),
                                 (F_KAMZOR - 10, 0.55, 0.65, 0.18, 0.15),
                                 (F_KAMZOR + 6, 0.2, 1.0, 0.35, 0.28),
                                 (F1, 0.12, 1.0, 0.4, 0.3)):
    C.key_gn(carpet, cmod, gn, "Activity", f, act)
    C.key_gn(carpet, cmod, gn, "Disorder", f, dis)
    C.key_gn(carpet, cmod, gn, "Flatten", f, flat)
    C.key_gn(carpet, cmod, gn, "Shorten", f, short)
C.set_interp(carpet, 'LINEAR', "Phase")

# --------------------------------------------------------------------------
# 4. Mucus layer riding on the cilia tips + trapped particles.
#    It moves while the cilia beat and stops when they fail.
# --------------------------------------------------------------------------
muc_mat, mnt, mb = C.principled("MucusFilm", (0.92, 0.86, 0.62), rough=0.3,
                                transmission=0.8, ior=1.36, alpha=0.4, coat=0.4)
mn = C.noise_tex(mnt, 60.0, 4, 0.6, C.texcoord(mnt, "Object"))
mnt.links.new(C.bump(mnt, mn.outputs["Fac"], 0.25, 0.002), C.sock(mb, "Normal"))
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=R_PATCH * 1.6)
mucus = C.mesh_object("MucusFilm", bm, muc_mat)
mucus.location = (0, 0, H_CIL * 1.7)

trap_mat, _, _ = C.principled("Debris", (0.16, 0.09, 0.04), rough=0.6)
import random  # noqa: E402
rng = random.Random(3)
bm = bmesh.new()
for _ in range(260):
    p = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.2, 0.2), rng.uniform(-0.0015, 0.0015)))
    C.add_sphere(bm, p, rng.uniform(0.0005, 0.0016), 1)
debris = C.mesh_object("TrappedDebris", bm, trap_mat)
debris.parent = mucus
debris.location = (0, 0, 0)

speed = {}
x = 0.0
for f in range(F0, F1 + 1):
    act = 1.0 if f < F_4C + 6 else C.lerp(1.0, 0.0, C.smoothstep(F_4C + 6, F_KAMZOR + 4, f))
    speed[f] = x
    x += 0.0009 * act * beat_rate(f) / 2.0
for f in range(F0, F1 + 1, 3):
    mucus.location.x = speed[f] - 0.08
    mucus.keyframe_insert("location", index=0, frame=f)
C.set_interp(mucus, 'LINEAR')

# --------------------------------------------------------------------------
# 5. Falling smoke particles (deterministic GN fall: z = land + drop - v*t)
# --------------------------------------------------------------------------
def falling(name, area, land_z, drop, speed_per_frame, t0, t1, rmin, rmax,
            density, mat, seed):
    g = C.GN(name)
    d = g.node("GeometryNodeDistributePointsOnFaces", distribute_method='RANDOM')
    g.links.new(g.geo_in(), d.inputs["Mesh"])
    C.sock(d, "Density").default_value = density
    C.sock(d, "Seed").default_value = seed
    p = d.outputs["Points"]
    tstart = g.rand(t0, t1, seed + 1)
    tt = g.math("SUBTRACT", g.time_s(), tstart)
    zz = g.math("MAXIMUM", 0.0, g.math("SUBTRACT", drop, g.math("MULTIPLY", tt, speed_per_frame)))
    sp = g.node("GeometryNodeSetPosition")
    g.links.new(p, sp.inputs["Geometry"])
    g.links.new(g.xyz(0, 0, zz), sp.inputs["Offset"])
    ico = g.node("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 1.0
    ico.inputs["Subdivisions"].default_value = 2
    ins = g.node("GeometryNodeInstanceOnPoints")
    g.links.new(sp.outputs[0], ins.inputs["Points"])
    g.links.new(ico.outputs[0], ins.inputs["Instance"])
    g.links.new(g.rand(rmin, rmax, seed + 2), ins.inputs["Scale"])
    r = g.node("GeometryNodeRealizeInstances")
    g.links.new(ins.outputs[0], r.inputs["Geometry"])
    g.output(g.smooth(g.set_material(r.outputs[0], mat)))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    for v in bm.verts:
        v.co.x *= area[0]
        v.co.y *= area[1]
    o = C.mesh_object(name, bm, None)
    o.location.z = land_z
    C.gn_modifier(o, g)
    return o


amber_mat, amt, amb = C.principled("SmokeParticle", (0.12, 0.065, 0.025), rough=0.45,
                                   emission=(1.0, 0.45, 0.1), emission_strength=0.35)
macro_fall = falling("MacroParticles", (1.6, 1.6), 0.03, 1.4, 0.012,
                     F0 - 60, F_4B - 20, 0.004, 0.011, 70, amber_mat, 21)
macro_fall.location.x, macro_fall.location.y = -2.2, 0.6
micro_fall = falling("MicroParticles", (0.12, 0.12), H_CIL * 1.0, 0.06, 0.0012,
                     F_4C - 10, F_KAMZOR + 20, 0.0004, 0.0012, 6500, amber_mat, 31)
C.hide_between(micro_fall, F_4C - 12)

# --------------------------------------------------------------------------
# 6. Camera: glide -> plunge (log-distance) -> orbit -> hold for 4C
# --------------------------------------------------------------------------
cam = C.camera("Cam_4", lens=35, clip_start=0.0005, clip_end=60,
               dof={"fstop": 2.8, "distance": 1.0})
glide = [(Vector((-3.5, -1.6, 0.8)), Vector((-3.0, -0.5, 0.0))),
         (Vector((-1.9, -1.4, 0.7)), Vector((-1.5, -0.4, 0.0)))]
orbit_c = Vector((0, 0, H_CIL * 0.6))
ORB_R0, ORB_H = 0.032, 0.0088
ang0, ang1 = math.radians(-105), math.radians(-70)


def orbit_pos(f):
    t = (f - F_PLUNGE_END) / (F_4C - F_PLUNGE_END)
    a = C.lerp(ang0, ang1, C.ease_in_out(t))
    return orbit_c + Vector((math.cos(a) * ORB_R0, math.sin(a) * ORB_R0, ORB_H))


def cpos(f):
    if f < F_4B:
        t = C.ease_in_out((f - F0) / (F_4B - F0))
        return glide[0][0].lerp(glide[1][0], t)
    if f < F_PLUNGE_END:
        t = C.ease_in_out((f - F_4B) / (F_PLUNGE_END - F_4B))
        a, b = glide[1][0], orbit_pos(F_PLUNGE_END)
        ta, tb = glide[1][1], orbit_c
        da, db = (a - ta).length, (b - tb).length
        d = math.exp(C.lerp(math.log(da), math.log(db), t))
        dirv = (a - ta).normalized().lerp((b - tb).normalized(), t).normalized()
        return ta.lerp(tb, min(1, t * 1.4)) + dirv * d
    if f < F_4C:
        return orbit_pos(f)
    t = C.ease_in_out((f - F_4C) / (F1 - F_4C))     # 4C: same spot, slow push
    p = orbit_pos(F_4C)
    return p.lerp(orbit_c, 0.22 * t)


def ctgt(f):
    if f < F_4B:
        t = C.ease_in_out((f - F0) / (F_4B - F0))
        return glide[0][1].lerp(glide[1][1], t)
    if f < F_PLUNGE_END:
        t = C.ease_in_out((f - F_4B) / (F_PLUNGE_END - F_4B))
        return glide[1][1].lerp(orbit_c, min(1, t * 1.4))
    return orbit_c


C.bake_camera(cam, range(F0, F1 + 1), cpos, ctgt)
for f in range(F0, F1 + 1):
    cam.data.dof.focus_distance = (cpos(f) - ctgt(f)).length
    cam.data.dof.aperture_fstop = 2.8 if f < F_4B else 16.0
    cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.keyframe_insert("aperture_fstop", frame=f)

# --------------------------------------------------------------------------
# 7. Lighting: soft top key, cool rim, endoscope-like light near the camera
# --------------------------------------------------------------------------
C.light("Key", 'AREA', (-2.0, -2.5, 4.0), (-1, 0, 0), 300, 5000, 3.0)
C.light("Rim", 'AREA', (2.5, 3.0, 1.5), (-1, 0, 0), 200, 8000, 2.0)
mk = C.light("MicroKey", 'AREA', (-0.05, -0.08, 0.12), (0, 0, 0), 0.5, 5200, 0.08,
             glossy=False)
mr = C.light("MicroRim", 'AREA', (0.08, 0.1, 0.03), (0, 0, 0), 0.35, 8500, 0.06)
cl = C.light("CamLight", 'POINT', (0, 0, 0), (0, 0, -1), 0.004, 4800, 0.01)
cl.parent = cam
cl.location = (0, 0.01, 0)

C.report(NAME, scn)
C.finish(scn, args, NAME)
