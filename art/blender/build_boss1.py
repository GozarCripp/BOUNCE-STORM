# Boss 1, Admiral Aqua-Zeta (art/ART_BIBLE.md §6): smug pop-idol fleet commander.
# Same base body and head shape as the player (one base body for the whole cast); her own face texture,
# huge pale-blonde drill twin tails, pink ribbons on the ties, and an admiral cap with a heart badge.
# Run inside Blender with art/blender/boss1.blend open:
#   ns = {'__file__': r'...\build_boss1.py'}; exec(open(ns['__file__'], encoding='utf-8').read(), ns)
#   ns['build_head']()                 step 1a: body + head + hair + cap
#   ns['turnaround'](path)             head close-ups around her
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
TEX_DIR = os.path.join(ROOT, 'art', 'textures')

SKIN = '#F0C3A0'
HAIR = '#F2E3A6'
EYE_TOP, EYE_BOTTOM = '#9FE3FF', '#1D5E8A'     # around #3AA0D5
PINK = '#FF2D95'
NAVY = '#1F2A55'
GOLD = '#FFC83D'
WHITE = '#FFFFFF'


def load(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


H = load('build_player_head.py')        # head_point, CENTER, strand, build_cap, outline, face_mat ...
H['SKIN'] = SKIN                        # face_mat reads its module's SKIN
PK = load('build_pickups.py')           # toon_mat, outline_mat, srgb
CENTER = H['CENTER']


def mat(name, hexc):
    return PK['toon_mat']('Boss1_' + name, hexc)


# ---------------------------------------------------------------- face: half-lidded, one brow up, smug smile
def paint_face(path, n=1024):
    FX, FZ = H['FX'], H['FZ']
    xs = -FX + (np.arange(n) + 0.5) / n * 2 * FX
    zs = -FZ + (np.arange(n) + 0.5) / n * 2 * FZ
    X, Z = np.meshgrid(xs, zs)
    px = 2 * FX / n
    img = np.zeros((n, n, 4))
    rgb = H['rgb']

    def put(mask, col, alpha=1.0):
        a = np.clip(mask, 0, 1)[..., None] * alpha
        c = np.broadcast_to(col if np.ndim(col) == 3 else np.asarray(col)[None, None, :], (n, n, 3))
        img[..., :3] = img[..., :3] * (1 - a) + c * a
        img[..., 3:] = img[..., 3:] * (1 - a) + a

    def soft(d):
        return np.clip(0.5 - d / (1.5 * px), 0, 1)

    def ell(cx, cz, rx, rz):
        r = np.sqrt(((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2)
        return (r - 1) * min(rx, rz)

    ink = rgb('#2A1410')
    for side in (1, -1):
        ex, ez = 0.035 * side, -0.012
        outer = side
        # half-lidded: the lid sits lower and flatter than the player's wide-open eye
        lid = ez + 0.0055 - 9.0 * (X - ex - 0.002 * outer) ** 2 + 0.0030 * outer * (X - ex) / 0.017
        below_lid = soft(Z - lid)
        put(soft(ell(ex, ez, 0.0172, 0.0165)) * below_lid, rgb('#FFFFFF'))
        t = np.clip((Z - (ez - 0.016)) / 0.030, 0, 1)[..., None]
        iris = rgb(EYE_TOP) * (1 - t) + rgb(EYE_BOTTOM) * t
        ix = ex - 0.003 * outer                     # glancing sideways at the player: a little smug
        put(soft(ell(ix, ez - 0.002, 0.0110, 0.0145)) * below_lid, iris)
        put(soft(ell(ix, ez - 0.003, 0.0042, 0.0068)) * below_lid, rgb('#0B2236'))
        put(soft(ell(ix + 0.0035 * outer, ez + 0.0015, 0.0030, 0.0030)) * below_lid, rgb('#FFFFFF'))
        put(soft(ell(ix - 0.005 * outer, ez - 0.0085, 0.0016, 0.0016)) * below_lid, rgb('#FFFFFF'))
        dx = (X - ex) * outer
        band = (Z >= lid - 0.0006) & (Z <= lid + 0.0038 + 0.0018 * np.clip(dx / 0.018, 0, 1)) & \
               (dx > -0.0190) & (dx < 0.0200)
        put(band.astype(float), ink)
        wing = (dx > 0.017) & (dx < 0.027) & (Z > lid + 0.0005) & (Z < lid + 0.0050 + (dx - 0.017) * 0.6)
        put(wing.astype(float), ink)
        low = soft(np.abs(ell(ex, ez, 0.0172, 0.0165)) - 0.0005) * (Z < ez - 0.007) * (dx > 0.006)
        put(low, ink, 0.8)
        # brows: her left one arched high (smug), right one level
        bx = X - ex
        lift = 0.009 if side > 0 else 0.0
        brow_z = ez + 0.030 + lift - (12.0 if side > 0 else 7.0) * bx ** 2 - 0.08 * (0.035 - np.abs(X))
        thick = 0.0015 * (1 - np.clip(dx / 0.02, -1, 1) * 0.4)
        put(soft(np.abs(Z - brow_z) - thick) * (np.abs(bx) < 0.0165), rgb('#C9AE62'))
        put(np.clip(1 - np.sqrt(((X - 0.047 * side) / 0.013) ** 2 + ((Z + 0.044) / 0.006) ** 2), 0, 1),
            rgb('#F28CA8'), 0.4)
    put(soft(np.abs(X - 0.002) - 0.0007) * (Z > -0.048) * (Z < -0.041), rgb('#B56E4C'), 0.8)
    # smug closed smile: wider than the player's, both corners up, the left a bit higher
    mz = -0.071 + 34.0 * X ** 2 + 0.10 * X
    put(soft(np.abs(Z - mz) - 0.0010) * (np.abs(X) < 0.016), rgb('#8A2E44'))
    im = bpy.data.images.get('Boss1_Face') or bpy.data.images.new('Boss1_Face', n, n, alpha=True)
    im.pixels.foreach_set(img.astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    return im


# ---------------------------------------------------------------- hair
def drill(side, turns=5.0, length=0.46, top=0.13, coil0=0.048, coil1=0.016, r0=0.056, r1=0.016, steps=60):
    """One big ringlet: from the tie it sweeps out and down, then coils as a tapering helix."""
    tie = Vector((0.095 * side, 0.03, 0.10))
    out = Vector((0.20 * side, 0.06, 0.02))
    pts, rad = [tie, tie + (out - tie) * 0.55], [0.030, 0.042]
    axis_top = out + Vector((0.0, 0.0, -0.02))
    for i in range(steps + 1):
        t = i / steps
        a = 2 * math.pi * turns * t * side + (0 if side > 0 else math.pi)
        c = coil0 + (coil1 - coil0) * t
        p = axis_top + Vector((c * math.cos(a), c * math.sin(a), -length * t))
        pts.append(p)
        rad.append(r0 + (r1 - r0) * t ** 0.8)
    rad[-1] = 0.004
    return H['strand'](pts, rad, res=3, bevel_res=2), tie


def bangs():
    """Swept, parted bangs (the player's are straight-cut): longer on her right, curving off the forehead."""
    parts = []
    front_y = H['front_y']
    for i, x in enumerate([-0.070, -0.048, -0.026, -0.006, 0.016, 0.040, 0.064]):
        c = (x + 0.07) / 0.134                       # 0 on her right .. 1 on her left
        zr = 0.087
        tip_z = -0.020 + 0.050 * c + (0.006 if i % 2 else 0)
        sweep = 0.020 * (1 - c)                      # swept toward her right
        pts = [Vector((x * 0.6, front_y(x * 0.6, 0.112, 1.0) + 0.02, 0.114)),
               Vector((x - sweep * 0.3, front_y(x, zr) - 0.012, zr - 0.010)),
               Vector((x - sweep, front_y(x, 0.02) - 0.019, tip_z + 0.025)),
               Vector((x - sweep * 1.4, front_y(x, 0.0) - 0.013, tip_z))]
        parts.append(H['strand'](pts, [0.014, 0.021, 0.014, 0.0]))
    for s in (1, -1):                                 # side locks to the jaw
        pts = [Vector((0.072 * s, -0.035, 0.07)), Vector((0.095 * s, -0.060, 0.0)),
               Vector((0.090 * s, -0.056, -0.08)), Vector((0.080 * s, -0.050, -0.15))]
        parts.append(H['strand'](pts, [0.022, 0.021, 0.016, 0.0]))
    return parts


def join_bms(name, bms, mats, loc):
    me = bpy.data.meshes.new(name)
    first = True
    for b in bms:
        t = bpy.data.meshes.new('t')
        b.to_mesh(t)
        b.free()
        if first:
            me = t
            me.name = name
            first = False
            continue
        b2 = bmesh.new()
        b2.from_mesh(me)
        b2.from_mesh(t)
        b2.to_mesh(me)
        b2.free()
        bpy.data.meshes.remove(t)
    for p in me.polygons:
        p.use_smooth = True
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def ribbon(tie_local, side, m_pink, m_out):
    """Pink bow on a twin-tail tie: knot + two loops + two tails."""
    bm = bmesh.new()

    def blob(c, r, rot=Matrix()):
        s = bmesh.new()
        bmesh.ops.create_uvsphere(s, u_segments=12, v_segments=8, radius=1.0)
        bmesh.ops.transform(s, matrix=Matrix.Translation(c) @ rot @ Matrix.Diagonal((*r, 1)), verts=s.verts)
        me = bpy.data.meshes.new('t')
        s.to_mesh(me)
        s.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    blob(Vector((0, 0, 0)), (0.020, 0.020, 0.020))
    for k in (-1, 1):                                 # loops fan front and back of the tie
        blob(Vector((0, k * 0.038, 0.018)), (0.014, 0.036, 0.022), Matrix.Rotation(k * 0.5, 4, 'X'))
        blob(Vector((0.010 * side, k * 0.016, -0.040)), (0.010, 0.016, 0.036), Matrix.Rotation(-k * 0.35, 4, 'X'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new('Boss1_Bow')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m_pink)
    me.materials.append(m_out)
    ob = bpy.data.objects.new('Boss1_Bow.' + ('L' if side > 0 else 'R'), me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = CENTER + tie_local
    H['outline'](ob, 0.003)
    return ob


def lathe_bm(profile, segs, slot_of=lambda i: 0):
    bm = bmesh.new()
    PK['lathe'](bm, profile, segs, mat_of=lambda i, k: slot_of(i))
    return bm


def admiral_cap(m_white, m_navy, m_gold, m_pink, m_out):
    """White-topped admiral cap with a navy band, navy peak, gold cord and a pink heart badge, tilted back."""
    bm = bmesh.new()
    W, N, G, P = 0, 1, 2, 3
    crown = [(0.0, 0.000), (0.098, 0.000), (0.100, 0.030), (0.106, 0.036),        # navy band
             (0.128, 0.050), (0.133, 0.062), (0.122, 0.070), (0.0, 0.074)]       # white top, flared
    b = lathe_bm(crown, 28, lambda i: N if i < 3 else W)
    me = bpy.data.meshes.new('t')
    b.to_mesh(me)
    b.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    # peak: a flattened half-disc at the front (-Y), angled down
    s = bmesh.new()
    rim = [s.verts.new((0.10 * math.cos(a), -0.10 * math.sin(a) - 0.0, 0.0)) for a in np.linspace(0.15, math.pi - 0.15, 9)]
    out = [s.verts.new((0.115 * math.cos(a), -0.155 * math.sin(a), -0.016)) for a in np.linspace(0.15, math.pi - 0.15, 9)]
    top = [s.verts.new(v.co + Vector((0, 0, 0.007))) for v in rim]
    otop = [s.verts.new(v.co + Vector((0, 0, 0.007))) for v in out]
    for i in range(8):
        s.faces.new((rim[i], rim[i + 1], out[i + 1], out[i]))
        s.faces.new((top[i], otop[i], otop[i + 1], top[i + 1]))
        s.faces.new((out[i], out[i + 1], otop[i + 1], otop[i]))
    s.faces.new((rim[0], out[0], otop[0], top[0]))
    s.faces.new((rim[8], top[8], otop[8], out[8]))
    for f in s.faces:
        f.material_index = N
    me = bpy.data.meshes.new('t')
    s.to_mesh(me)
    s.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    # gold cord across the front of the band
    cord = H['strand']([Vector((0.085 * math.cos(a), -0.085 * math.sin(a) * 1.05, 0.006)) for a in np.linspace(0.35, math.pi - 0.35, 6)],
                       [0.004] * 6, res=4, bevel_res=1)
    me = bpy.data.meshes.new('t')
    cord.to_mesh(me)
    cord.free()
    n0 = len(bm.faces)
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]:
        f.material_index = G
    # heart badge on the band front: two lobes + a point, gold backing
    for col, grow, dy in ((G, 1.25, 0.0), (P, 1.0, -0.006)):
        n0 = len(bm.faces)
        for lx in (-1, 1):
            c = bmesh.new()
            bmesh.ops.create_uvsphere(c, u_segments=10, v_segments=6, radius=1.0)
            bmesh.ops.transform(c, matrix=Matrix.Translation((lx * 0.0085 * grow, -0.103 + dy, 0.030)) @
                                Matrix.Diagonal((0.011 * grow, 0.005, 0.011 * grow, 1)), verts=c.verts)
            me = bpy.data.meshes.new('t')
            c.to_mesh(me)
            c.free()
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        c = bmesh.new()
        bmesh.ops.create_cone(c, cap_ends=True, segments=3, radius1=0.016 * grow, radius2=0.001, depth=0.022 * grow)
        bmesh.ops.transform(c, matrix=Matrix.Translation((0, -0.103 + dy, 0.017)) @ Matrix.Rotation(math.pi, 4, 'X') @
                            Matrix.Diagonal((1, 0.3, 1, 1)), verts=c.verts)
        me = bpy.data.meshes.new('t')
        c.to_mesh(me)
        c.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index = col
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('Boss1_Cap')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = p.material_index != N
    for m in (m_white, m_navy, m_gold, m_pink, m_out):
        me.materials.append(m)
    ob = bpy.data.objects.new('Boss1_Cap', me)
    bpy.context.scene.collection.objects.link(ob)
    # sits on the crown, tilted back and a little to her left: jaunty
    ob.matrix_world = (Matrix.Translation(CENTER + Vector((0.004, 0.012, 0.098))) @
                       Matrix.Rotation(math.radians(-14), 4, 'X') @ Matrix.Rotation(math.radians(-6), 4, 'Y'))
    H['outline'](ob, 0.003)
    return ob


# ---------------------------------------------------------------- build
def build_head():
    blk = load('build_player_blockout.py')
    blk['build'](include_head=False, body_hex=SKIN)
    for o in bpy.data.objects:
        if o.name.startswith(('Ruler', 'RulerNum')):
            o.hide_render = o.hide_viewport = True
    skin = bpy.data.materials['Player_Skin']
    skin.name = 'Boss1_Skin'
    out = PK['outline_mat']()
    img = paint_face(os.path.join(TEX_DIR, 'boss1_face.png'))
    fm = H['face_mat'](PK, img)
    fm.name = 'Boss1_Face'
    head = H['build_head'](skin, fm, out)
    head.name = head.data.name = 'Boss1_Head'

    m_hair = mat('Hair', HAIR)
    cap_bm = H['build_cap']()
    parts = [cap_bm] + bangs()
    ties = []
    for s in (1, -1):
        d, tie = drill(s)
        parts.append(d)
        ties.append((tie, s))
    hair = join_bms('Boss1_Hair', parts, [m_hair, out], CENTER)
    sol = hair.modifiers.new('Thickness', 'SOLIDIFY')
    sol.thickness, sol.offset = 0.006, -1
    H['outline'](hair, 0.0035)

    m_pink = mat('Pink', PINK)
    bows = [ribbon(t, s, m_pink, out) for t, s in ties]
    cap = admiral_cap(mat('White', WHITE), mat('Navy', NAVY), mat('Gold', GOLD), m_pink, out)

    root = bpy.data.objects['PlayerBlockout']
    root.name = 'Boss1'
    bpy.data.objects['PlayerBlockout_Fused'].name = 'Boss1_Body'
    for o in [head, hair, cap] + bows:
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    return {o.name: tri(o) for o in [head, hair, cap] + bows}


def turnaround(path, views=(0, 35, 90, 160), size=(560, 760)):
    """The player's head close-up rig, pulled back so the drills fit."""
    src = open(os.path.join(HERE, 'build_player_head.py'), encoding='utf-8').read()
    src = src.replace("cam.location = (0, -1.25, 0.06)", "cam.location = (0, -1.95, -0.02)")
    src = src.replace("rig.location = CENTER + Vector((0, 0, -0.03))", "rig.location = CENTER + Vector((0, 0, -0.03))")
    ns = {'__file__': os.path.join(HERE, 'build_player_head.py')}
    exec(src, ns)
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = PK['srgb']('#9FD8EF')
    body = bpy.data.objects['Boss1_Body']           # head sheets show head, hair and cap only
    body.hide_render = True
    try:
        r = ns['head_turnaround'](path, views=views, size=size)
    finally:
        body.hide_render = False
    for n in ('HeadRig', 'HeadCam', 'HeadSun'):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o)
    return r
