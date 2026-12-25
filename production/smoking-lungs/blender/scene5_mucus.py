"""
SCENE 5 - MUCUS ACCUMULATION
Master timeline 30.12 s - 36.34 s  (frames 904 - 1089)

Narration: "Ab jab ye cilia theek se kaam nahin karte, toh phephdon mein
balgam aur haanikaarak kan jama hone lagte hain."

Shots (absolute frames):
  5A 904-980   inside a bronchus, low over the tired, flattened lining;
               the camera starts to travel forward
  5B 981-1089  slow forward dolly; thick yellow-grey mucus oozes from gland
               openings and pools along the walls ("balgam" 999); dark tar
               particles become visible trapped inside it ("kan" 1044); the
               airway visibly narrows (lining swells via a shape key)

Mucus = animated metaballs (they merge naturally into gel-like pools).

Run:  blender -b -P scene5_mucus.py -- --render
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

NAME = "scene5_mucus"
args = C.parse_args()
scn = C.new_scene(NAME, 30.12, 36.34)
F0, F1 = scn.frame_start, scn.frame_end      # 904 .. 1089
F_5B = C.fr(32.7)                            # 981
F_BALGAM = C.fr(33.3)                        # 999
F_KAN = C.fr(34.8)                           # 1044

C.world((0.004, 0.008, 0.01), 1.0)
rng = random.Random(5)

# --------------------------------------------------------------------------
# Bronchus tunnel (radius 1 unit), gently curving, branching hint at the end
# --------------------------------------------------------------------------
pts = [(0, 0, 0), (0, 4, 0.2), (0.5, 8, 0.1), (0.3, 12, -0.4), (-0.4, 16, -0.6),
       (-0.6, 20, -0.4)]
path = C.Path(pts)
R0 = 1.0


def wall_r(u, th, d):
    s = u * path.length
    r = R0 * (1 + 0.018 * max(0.0, math.sin(2 * math.pi * s / 0.55)) ** 4)  # cartilage
    r *= 1 + 0.06 * C.noise.noise(Vector((s * 0.8, math.cos(th) * 2, math.sin(th) * 2)))
    # longitudinal mucosal folds
    r *= 1 + 0.008 * math.sin(th * 9 + 0.3 * s)
    return r


lin_mat, lnt, lb, lcol = C.tissue_material(
    "BronchusLining", (0.6, 0.22, 0.2), (0.38, 0.1, 0.1), wet=0.45,
    bump_scale=12.0, bump_strength=0.3, sss_scale=0.05)
# "tired" lining: dull, darker, flattened-cilia velvet
vel = C.noise_tex(lnt, 90.0, 2, 0.5, C.texcoord(lnt, "Object"))
vcol, _ = C.mix_color(lnt, C.math_node(lnt, "MULTIPLY", vel.outputs["Fac"], 0.35),
                      lcol, (0.5, 0.33, 0.28))
lnt.links.new(vcol, C.sock(lb, "Base Color"))
# gland openings: small dark dimples
gl = C.voronoi_tex(lnt, 3.5, 'F1', C.texcoord(lnt, "Object"))
dimple, _ = C.map_range(lnt, gl.outputs["Distance"], 0.03, 0.09, 1.0, 0.0)
gcol, _ = C.mix_color(lnt, dimple, vcol, (0.18, 0.05, 0.05))
lnt.links.new(gcol, C.sock(lb, "Base Color"))

tunnel = C.make_tube("Bronchus", path, wall_r, n_around=96, n_along=700,
                     mat=lin_mat)
# swelling / narrowing shape key (inflamed, congested airway)
tunnel.shape_key_add(name="Basis")
sk = tunnel.shape_key_add(name="Narrow")
# rings are generated in order (n_around verts per ring): pull each ring
# towards its centre line point.
N_AR, N_AL = 96, 700
for i in range(N_AL + 1):
    c = path.at(i / N_AL)
    for j in range(N_AR):
        idx = i * N_AR + j
        co = tunnel.data.vertices[idx].co
        sk.data[idx].co = c + (co - c) * 0.82
sk.value = 0.0
sk.keyframe_insert("value", frame=F_BALGAM - 10)
sk.value = 1.0
sk.keyframe_insert("value", frame=F1)

# --------------------------------------------------------------------------
# Mucus: metaball blobs on the walls, growing in staggered waves
# --------------------------------------------------------------------------
muc_mat, mnt, mb = C.principled("Mucus", (0.8, 0.8, 0.4), rough=0.32,
                                sss=0.2, sss_radius=(0.8, 0.9, 0.4),
                                sss_scale=0.3, transmission=0.1, ior=1.38,
                                coat=0.25)
mn = C.noise_tex(mnt, 6.0, 5, 0.6, C.texcoord(mnt, "Object"))
mcol, _ = C.ramp(mnt, mn.outputs["Fac"], [(0.3, (0.42, 0.5, 0.22)),
                                          (0.7, (0.7, 0.78, 0.3))])
mnt.links.new(mcol, C.sock(mb, "Base Color"))

mball = bpy.data.metaballs.new("MucusMB")
mball.resolution = 0.05
mball.render_resolution = 0.025
mball.threshold = 0.6
mobj = C.link(bpy.data.objects.new("Mucus", mball))
mball.materials.append(muc_mat)

debris_mat, _, _ = C.principled("TarParticles", (0.06, 0.04, 0.02), rough=0.55)
dbm = bmesh.new()
blobs = []
for k in range(70):
    u = rng.uniform(0.1, 0.95)
    c = path.at(u)
    T = path.tangent(u)
    down = (Vector((0, 0, -1)) - T * Vector((0, 0, -1)).dot(T)).normalized()
    # favour the floor and lower walls (gravity pooling)
    th = rng.gauss(0.0, 1.0)
    if u < 0.62 and abs(th) < 0.6:      # keep the camera's lane clear
        th = math.copysign(0.6 + abs(th), th if th else 1.0)
    n = Matrix.Rotation(th, 3, T) @ down
    surf = c + n * R0 * 0.86
    t_grow = int(C.lerp(F_BALGAM - 8, F1 - 20, rng.random() ** 1.4))
    size = rng.uniform(0.35, 0.7)
    # flat, elongated pools lying on the wall (local z = wall normal)
    side = n.cross(T).normalized()
    rot = Matrix((T, side, n)).transposed().to_quaternion()
    for sub in range(3):
        e = mball.elements.new()
        e.type = 'ELLIPSOID'
        e.co = surf + T * rng.uniform(-0.5, 0.5) * size + side * rng.uniform(-0.3, 0.3) * size
        e.rotation = rot
        e.size_x, e.size_y, e.size_z = 1.6, 1.0, 0.45
        e.radius = 0.001
        e.keyframe_insert("radius", frame=t_grow)
        e.radius = size * rng.uniform(0.6, 0.9)
        e.keyframe_insert("radius", frame=min(F1, t_grow + rng.randint(25, 45)))
    blobs.append((surf, size, t_grow))
    # tar specks trapped inside pools that exist by "kan"
    if t_grow < F_KAN - 20:
        for _ in range(rng.randint(4, 9)):
            p = surf + T * rng.uniform(-0.45, 0.45) * size \
                + side * rng.uniform(-0.3, 0.3) * size + n * rng.uniform(-0.05, 0.1) * size
            C.add_sphere(dbm, p, rng.uniform(0.01, 0.025), 1)
debris = C.mesh_object("TrappedTar", dbm, debris_mat)
# specks fade into visibility around "kan" (they sit inside the gel)
C.hide_between(debris, F_KAN - 15)

# --------------------------------------------------------------------------
# Camera: low forward dolly along the floor of the airway
# --------------------------------------------------------------------------
cam = C.camera("Cam_5", lens=20, clip_start=0.01, clip_end=100,
               dof={"fstop": 4.0, "distance": 2.0})


def cam_u(f):
    if f < F_5B:      # starts nearly still, then accelerates
        t = (f - F0) / (F_5B - F0)
        return 0.02 + 0.08 * t * t
    t = (f - F_5B) / (F1 - F_5B)
    return 0.10 + 0.40 * t


def cpos(f):
    u = cam_u(f)
    c = path.at(u)
    T = path.tangent(u)
    down = (Vector((0, 0, -1)) - T * Vector((0, 0, -1)).dot(T)).normalized()
    return c + down * 0.45


def ctgt(f):
    u = min(1.0, cam_u(f) + 0.12)
    c = path.at(u)
    T = path.tangent(u)
    down = (Vector((0, 0, -1)) - T * Vector((0, 0, -1)).dot(T)).normalized()
    return c + down * 0.25


C.bake_camera(cam, range(F0, F1 + 1), cpos, ctgt)
cam.data.dof.focus_distance = 2.5

tl = C.light("TravelLight", 'POINT', (0, 0, 0), (0, 0, -1), 22, 4600, 0.25)
tl.parent = cam
tl.location = (0, 0.25, 0.1)
fl = C.light("FrontGlow", 'POINT', (0, 0, 0), (0, 0, -1), 50, 5200, 0.5)
C.bake_object_path(fl, range(F0, F1 + 1),
                   lambda f: path.at(min(1.0, cam_u(f) + 0.2)))

C.report(NAME, scn)
C.finish(scn, args, NAME)
