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


# ================================================================ step 1b: outfit
# White racerback one-piece with pink hearts (sporty, full coverage: boy-leg cut, scoop front, racer straps),
# a short navy admiral coat worn open on the shoulders with gold trim, and gold fringed epaulettes.
# Garments are cut from the body surface like the player's (build_player_outfit.garment), so they fit and
# can share the body's skin weights.
NAVY_COAT = '#1F2A55'
SPLIT_Y = -0.01                     # front (-Y) / back boundary through the torso


def hearts_mat(name='Boss1_Suit', base_hex=WHITE, heart_hex=PINK, scale=22.0, size=4.0, bake=False):
    """Toon cloth with a grid of small upright hearts in object space (implicit heart curve per cell)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    def math_(op, a, b=None):
        n = N('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    tc = N('ShaderNodeTexCoord')
    sc_ = N('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.inputs['Scale'].default_value = scale
    L(tc.outputs['Object'], sc_.inputs[0])
    fr = N('ShaderNodeVectorMath'); fr.operation = 'FRACTION'
    L(sc_.outputs['Vector'], fr.inputs[0])
    sep = N('ShaderNodeSeparateXYZ')
    L(fr.outputs['Vector'], sep.inputs[0])
    ux = math_('MULTIPLY', math_('SUBTRACT', sep.outputs['X'], 0.5), size)
    vy = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', sep.outputs['Z'], 0.5), size), 0.25)
    x2 = math_('MULTIPLY', ux, ux)
    y2 = math_('MULTIPLY', vy, vy)
    a = math_('SUBTRACT', math_('ADD', x2, y2), 1.0)
    a3 = math_('MULTIPLY', math_('MULTIPLY', a, a), a)
    y3 = math_('MULTIPLY', y2, vy)
    f = math_('SUBTRACT', a3, math_('MULTIPLY', x2, y3))
    inside = math_('LESS_THAN', f, 0.0)
    pick = N('ShaderNodeMix'); pick.data_type = 'RGBA'
    pick.inputs['A'].default_value = PK['srgb'](base_hex)
    pick.inputs['B'].default_value = PK['srgb'](heart_hex)
    L(inside, pick.inputs['Factor'])
    dif = N('ShaderNodeBsdfDiffuse')
    s2r = N('ShaderNodeShaderToRGB')
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    sh = PK['SHADOW']
    e = ramp.color_ramp.elements
    e[0].color = tuple(0.45 + 0.55 * sh[i] for i in range(3)) + (1,)
    e[1].position, e[1].color = 0.3, (1, 1, 1, 1)
    shade = N('ShaderNodeMix'); shade.data_type = 'RGBA'; shade.blend_type = 'MULTIPLY'
    shade.inputs['Factor'].default_value = 1.0
    em = N('ShaderNodeEmission')
    out = N('ShaderNodeOutputMaterial')
    L(dif.outputs[0], s2r.inputs[0]); L(s2r.outputs['Color'], ramp.inputs['Fac'])
    L(pick.outputs['Result'], shade.inputs['A']); L(ramp.outputs['Color'], shade.inputs['B'])
    L(pick.outputs['Result'] if bake else shade.outputs['Result'], em.inputs['Color'])   # bake: flat colour
    L(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = PK['srgb'](base_hex)
    return m


def _plane_line(p0, p1, off, side):
    """Bisect plane parallel to the 2D line p0->p1 (x, z), offset `off` along its normal, on one side (+1/-1 x)."""
    d = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized()
    n = Vector((d.y, -d.x))
    co = Vector((p0[0], p0[1])) + n * off
    return ((co.x * side, 0, co.y), (n.x * side, 0, n.y))


def _seg_dist(px, pz, a, b):
    ab = Vector((b[0] - a[0], b[1] - a[1]))
    ap = Vector((px - a[0], pz - a[1]))
    t = max(0.0, min(1.0, ap.dot(ab) / ab.length_squared))
    return (ap - ab * t).length


def swimsuit(body, mats):
    O = load('build_player_outfit.py')
    LEG, ARM, NECK, SHOULDER, BACK = 0.745, 1.17, 1.245, 1.335, 1.12
    P1, P2 = (0.0, 1.165), (0.078, SHOULDER)        # racer strap from mid-back up to the shoulder top
    SW = 0.021                                       # half strap width

    def keep(c):
        ax, z = abs(c.x), c.z
        if z < LEG or z > SHOULDER:
            return False
        if z <= 0.98:
            return ax <= 0.25
        if z <= BACK:
            return ax <= 0.16
        if c.y < SPLIT_Y:                            # front: scoop neck + straps, like the player's top
            if z <= ARM:
                return ax <= 0.15
            if z <= NECK:
                return ax <= 0.125
            return 0.050 <= ax <= 0.105
        if z <= P1[1]:                               # back: centre column, then the racer straps
            return ax <= SW
        return _seg_dist(ax, z, P1, P2) <= SW

    def trim(c):
        if c.z < LEG + 0.016:
            return True
        if c.y < SPLIT_Y:
            return c.z > NECK - 0.010
        return c.z > BACK + 0.012

    Z, X = O['Z'], O['X']
    planes = [Z(LEG), Z(0.98), Z(BACK), Z(ARM), Z(NECK), Z(SHOULDER), Z(LEG + 0.016), Z(NECK - 0.010),
              Z(BACK + 0.012), Z(P1[1])]
    for s in (1, -1):
        planes += [X(0.25 * s), X(0.16 * s), X(0.15 * s), X(0.125 * s), X(0.105 * s), X(0.050 * s), X(SW * s),
                   _plane_line(P1, P2, SW, s), _plane_line(P1, P2, -SW, s)]

    def chest(co):
        return abs(co.x) < 0.125 and co.y < 0.0 and 1.05 < co.z < NECK - 0.012

    ob = O['garment'](body, 'Boss1_Suit', planes, keep, trim, 0.0045, mats, smooth=(chest, 40))
    return ob


def coat(body, mats):
    """Short navy coat worn open: cropped at the waist, sleeves to mid upper arm, gold trim on every edge."""
    O = load('build_player_outfit.py')
    HEM, TOP, CUFF, OPEN, NECKR = 1.04, 1.37, 0.33, 0.095, 0.072
    T = 0.016

    def keep(c):
        ax, z = abs(c.x), c.z
        if z < HEM or z > TOP or ax > CUFF:
            return False
        if ax < NECKR and z > 1.30:                  # neck hole
            return False
        if c.y < SPLIT_Y and ax < OPEN:              # open front
            return False
        return True

    def trim(c):
        ax = abs(c.x)
        return (c.z < HEM + T or ax > CUFF - T or (c.y < SPLIT_Y and ax < OPEN + T) or
                (ax < NECKR + T and c.z > 1.29))

    Z, X = O['Z'], O['X']
    planes = [Z(HEM), Z(TOP), Z(HEM + T), Z(1.30), Z(1.29)]
    for s in (1, -1):
        planes += [X(CUFF * s), X((CUFF - T) * s), X(OPEN * s), X((OPEN + T) * s), X(NECKR * s), X((NECKR + T) * s)]

    def drape(co):                                   # fabric spans the chest instead of hugging it
        return co.y < SPLIT_Y and 1.05 < co.z < 1.28 and abs(co.x) < 0.17

    ob = O['garment'](body, 'Boss1_Coat', planes, keep, trim, 0.020, mats, smooth=(drape, 30))
    ob.modifiers['Thickness'].thickness = 0.007
    return ob


def epaulettes(body, m_gold, m_out):
    """Gold shoulder boards with a fringe of short cords along the outer edge."""
    from mathutils.bvhtree import BVHTree
    O = load('build_player_outfit.py')
    ref = O['body_bmesh'](body)
    tree = BVHTree.FromBMesh(ref)
    obs = []
    for s, side in ((1, 'L'), (-1, 'R')):
        hit = tree.ray_cast(Vector((0.20 * s, 0.01, 1.6)), Vector((0, 0, -1)))
        top = hit[0] + Vector((0, 0, 0.026))         # above the coat
        nrm = hit[1]
        bm = bmesh.new()
        tilt = Matrix.Rotation(math.atan2(-nrm.x, nrm.z), 4, 'Y')
        pad = bmesh.new()
        bmesh.ops.create_uvsphere(pad, u_segments=16, v_segments=6, radius=1.0)
        bmesh.ops.transform(pad, matrix=tilt @ Matrix.Diagonal((0.075, 0.055, 0.012, 1)), verts=pad.verts)
        me = bpy.data.meshes.new('t'); pad.to_mesh(me); pad.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        for i in range(9):                            # fringe hangs off the outer edge
            a = math.radians(-60 + 15 * i)
            p = tilt @ Vector((0.070 * math.cos(a), 0.052 * math.sin(a), 0))
            c = bmesh.new()
            bmesh.ops.create_cone(c, cap_ends=True, segments=6, radius1=0.006, radius2=0.006, depth=0.04)
            bmesh.ops.transform(c, matrix=Matrix.Translation(p + Vector((0.006, 0, -0.022))), verts=c.verts)
            me = bpy.data.meshes.new('t'); c.to_mesh(me); c.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        if s < 0:                                     # mirror the fringe side for the right shoulder
            bmesh.ops.scale(bm, vec=(-1, 1, 1), verts=bm.verts)
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            f.smooth = True
        me = bpy.data.meshes.new('Boss1_Epaulette.' + side)
        bm.to_mesh(me); bm.free()
        me.materials.append(m_gold); me.materials.append(m_out)
        ob = bpy.data.objects.new('Boss1_Epaulette.' + side, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = top
        H['outline'](ob, 0.003)
        obs.append(ob)
    ref.free()
    return obs


def build_outfit():
    for o in list(bpy.data.objects):
        if o.name.startswith(('Boss1_Suit', 'Boss1_Coat', 'Boss1_Epaulette')):
            m = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(m)
    out = PK['outline_mat']()
    body = bpy.data.objects['Boss1_Body']
    pink, navy, gold = mat('Pink', PINK), mat('Navy', NAVY_COAT), mat('Gold', GOLD)
    parts = [swimsuit(body, [hearts_mat(), pink, out]), coat(body, [navy, gold, out])]
    parts += epaulettes(body, gold, out)
    root = bpy.data.objects['Boss1']
    for o in parts:
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    return {o.name: tri(o) for o in parts}


def figure_sheet(path, views=(0, 35, 90, 180), size=(520, 900), tmp_dir=None, ortho=2.05, elev=0.0, aim_z=0.98,
                 root_name='Boss1'):
    """Full-figure toon renders around her (degrees, 0 = front), side by side in one PNG."""
    sc = bpy.context.scene
    root = bpy.data.objects[root_name]
    for n in ('FigCam', 'FigSun'):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o)
    cam = bpy.data.objects.new('FigCam', bpy.data.cameras.new('FigCam'))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', ortho
    e = math.radians(elev)                           # elev > 0 looks down on her, like the game camera
    cam.location = (0, -6 * math.cos(e), aim_z + 6 * math.sin(e))
    cam.rotation_euler = (math.radians(90) - e, 0, 0)
    sun = bpy.data.objects.new('FigSun', bpy.data.lights.new('FigSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle = 4, 0.0
    sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
    sun.data.use_shadow = False                       # flat toon bands, no self-shadow speckle on low meshes
    w = bpy.data.worlds.get('Boss1_World') or bpy.data.worlds.new('Boss1_World')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = PK['srgb']('#9FD8EF')
    w.node_tree.links.new(bg.outputs[0], w.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
    sc.world = w
    sc.camera = cam
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.film_transparent = False
    tmp_dir = tmp_dir or os.path.dirname(path)
    tiles = []
    rot0 = root.rotation_euler.z
    try:
        for i, deg in enumerate(views):
            root.rotation_euler.z = rot0 + math.radians(deg)
            tmp = os.path.join(tmp_dir, f'_fig_{i}.png')
            sc.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(tmp, check_existing=False)
            tiles.append(np.array(im.pixels[:], dtype=np.float32).reshape(size[1], size[0], 4))
            bpy.data.images.remove(im)
            os.remove(tmp)
    finally:
        root.rotation_euler.z = rot0
    sheet = np.concatenate(tiles, axis=1)
    out = bpy.data.images.new('fig_sheet', sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw, out.file_format = path, 'PNG'
    out.save()
    bpy.data.images.remove(out)
    for o in (cam, sun):
        bpy.data.objects.remove(o)
    return path


# ================================================================ step 1c: battle-ring float
# The browser's boss rig (index.html buildBoss) in metres: it scales the girl x9, so every size here is
# the browser's / 9, with browser height y mapped to z = (y + 6.3) / 9 above her feet.
RING_PINK, RING_GREY, HULL_DARK, CHROME = '#FF7AC8', '#DCDCDC', '#2C2350', '#DFE6F0'
# David 2026-12-22: a fat inner tube she sits snug in, arms resting just above it (the browser's was a thin float)
RING_OUT, RING_IN = 1.12, 0.36      # outer / inner radius of the tube (m)
RING_Z, RING_SQUASH = 0.86, 0.62    # tube centre height above her feet; vertical squash of the tube


def _bz(y):
    return (y + 6.3) / 9


def _finish(name, bm, mats_, outline=0.006):
    for f in bm.faces:
        f.smooth = True
    ob = PK['finish'](name, bm, mats_, (0, 0, 0), crease_deg=50)
    ob.modifiers['PREVIEW_Outline'].thickness = outline
    return ob


def battle_ring(P='Boss1_', nu=48, nv=16, hull=48, parent=True):
    E = load('build_enemies.py')
    for o in list(bpy.data.objects):
        if o.name.startswith((P + 'Ring', P + 'Turret')):
            m = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(m)
    PINKR, GREY, WHITE_, DARK, CHR, NEON = range(6)
    ms = [mat('RingPink', RING_PINK), mat('RingGrey', RING_GREY), mat('White', WHITE), mat('Hull', HULL_DARK),
          mat('Chrome', CHROME), mat('Pink', PINK)]
    zr = RING_Z
    R, r = (RING_OUT + RING_IN) / 2, (RING_OUT - RING_IN) / 2
    k_hull = RING_OUT / (11.8 / 9)
    bm = bmesh.new()
    # the float: striped, flattened torus
    n0 = len(bm.verts)
    E['torus'](bm, R, r, nu, nv, zr, lambda i, j: PINKR if (i // (nu // 24)) % 2 == 0 else GREY)
    bm.verts.ensure_lookup_table()
    for v in bm.verts[n0:]:
        v.co.z = zr + (v.co.z - zr) * RING_SQUASH
    # eight rope grab-handles: horizontal half-loops bulging outward
    for i in range(8):
        a = i * 2 * math.pi / 8 + math.pi / 8
        s_ = bmesh.new()
        k = 10
        HR, Hr = 0.10, 0.018
        rings = []
        for u in range(k + 1):
            t = math.pi * u / k
            c = Vector((HR * math.sin(t), HR * math.cos(t), 0))          # bulges along +x (outward before rotation)
            tan = Vector((math.cos(t), -math.sin(t), 0))
            nrm = Vector((math.sin(t), math.cos(t), 0))
            rings.append([s_.verts.new(c + (nrm * math.cos(2 * math.pi * j / 6) + Vector((0, 0, 1)) * math.sin(2 * math.pi * j / 6)) * Hr)
                          for j in range(6)])
        for u in range(k):
            for j in range(6):
                j2 = (j + 1) % 6
                s_.faces.new((rings[u][j], rings[u + 1][j], rings[u + 1][j2], rings[u][j2]))
        bmesh.ops.transform(s_, matrix=Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((RING_OUT - 0.03, 0, zr)), verts=s_.verts)
        E['_merge'](bm, s_, WHITE_)
    # dark hull dish under the float, and a pink neon line round its rim
    s_ = bmesh.new()
    PK['lathe'](s_, [(rr / 9 * k_hull, zr + y / 9) for rr, y in [(0, -2.8), (4, -2.6), (8.5, -1.8), (11.2, -.7), (11.8, -.1), (11, 0)]], hull)
    E['_merge'](bm, s_, DARK)
    E['torus'](bm, RING_OUT - 0.02, 0.025, hull, 6, zr - 0.5 / 9, lambda i, j: NEON)
    ring = _finish(P + 'Ring', bm, ms)
    parts = [ring]
    for k, side in ((1, 'L'), (-1, 'R')):
        base = bmesh.new()
        PK['lathe'](base, [(r / 9, y / 9) for r, y in [(0, -1.6), (1.5, -1.6), (1.6, -1.2), (1.2, 0), (1.25, .3), (0, .4)]], 20,
                    mat_of=lambda i, j: CHR)
        bo = _finish(P + 'TurretBase.' + side, base, ms, 0.004)
        bo.location = (k * (RING_OUT + 0.12), 0, zr + 0.05)
        head = bmesh.new()                            # yaw part: its origin is the pivot Unity turns
        E['ellipsoid'](head, Vector((0, 0, .4 / 9)), (1.1 / 9, 1.1 / 9, .95 / 9), DARK, u=16, v=8)
        for b in (-1, 1):                             # twin cannons pointing forward (-Y), pink neon muzzles
            c = bmesh.new()
            PK['lathe'](c, [(0, 0), (.24 / 9, 0), (.18 / 9, 2.6 / 9), (0, 2.6 / 9)], 10)
            bmesh.ops.transform(c, matrix=Matrix.Translation((b * .45 / 9, -.2 / 9, .5 / 9)) @ Matrix.Rotation(math.radians(90), 4, 'X'),
                                verts=c.verts)
            E['_merge'](head, c, CHR)
            m = bmesh.new()
            E['torus'](m, .19 / 9, .06 / 9, 12, 5, 0, lambda i, j: NEON)
            bmesh.ops.transform(m, matrix=Matrix.Translation((b * .45 / 9, -2.8 / 9, .5 / 9)) @ Matrix.Rotation(math.radians(90), 4, 'X'),
                                verts=m.verts)
            E['_merge'](head, m, NEON)
        E['ellipsoid'](head, Vector((0, -.98 / 9, .85 / 9)), (.26 / 9, .12 / 9, .26 / 9), NEON, u=10, v=5)   # glowing lens
        ho = _finish(P + 'Turret.' + side, head, ms, 0.004)
        ho.parent = bo
        ho.location = (0, 0, 0)
        parts += [bo, ho]
    root = bpy.data.objects['Boss1']
    for o in (parts if parent else []):
        if o.parent is None:
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    return {o.name: tri(o) for o in parts} | {'total': sum(tri(o) for o in parts)}



# ================================================================ step 1d: game mesh
# Low-poly copies in the `Game` collection, built with the player's game-mesh tools (build_player_game.py)
# on her own preview shapes. Budget: <= 15k tris with the ring, <= 4 materials (skin, hair, gear atlas, ...).
LEG_CUT = 0.62          # body below this sits inside the tube and hull: dropped (the browser's seated boss has no legs)
ATLAS = 1024
PATCHES = [PINK, NAVY_COAT, GOLD, WHITE, RING_PINK, RING_GREY, HULL_DARK, CHROME]   # right quarter, top to bottom


def patch_uv(hex_):
    i = PATCHES.index(hex_)
    return (0.875, 1.0 - (i + 0.5) / len(PATCHES))


def _uv_by_slot(ob, slot_hex, keep_slot=None):
    """Flat atlas UV per face from its material slot (slot_hex[slot] -> patch); keep_slot keeps its unwrap."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uvd = me.uv_layers.active.data
    for p in me.polygons:
        if p.material_index == keep_slot:
            continue
        uv = patch_uv(slot_hex[min(p.material_index, len(slot_hex) - 1)])
        for li in p.loop_indices:
            uvd[li].uv = uv


def _game_body(G, target=2400, seed=5):
    me = G['rest_mesh'](bpy.data.objects['Boss1_Body'])
    ob = G['new_obj']('Game_Body', me)
    G['activate'](ob)
    bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=True, use_preserve_sharp=False, use_preserve_boundary=False,
                                     smooth_normals=True, mode='FACES', target_faces=target, seed=seed)
    for p in ob.data.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < LEG_CUT for v in f.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _game_hair(G, res_div=3, bevel_res=1, cap=(24, 7)):
    orig = H['strand']
    H['strand'] = lambda pts, rad, res=6, **_: orig(pts, rad, res=max(1, res // res_div) if res > 3 else 1,
                                                    bevel_res=bevel_res)
    try:
        parts = [H['build_cap'](n_around=cap[0], n_rows=cap[1])] + bangs() + [drill(s, steps=40)[0] for s in (1, -1)]
    finally:
        H['strand'] = orig
    counts = [len(b.verts) for b in parts]
    me = bpy.data.meshes.new('Game_Hair')
    first = True
    for b in parts:
        t = bpy.data.meshes.new('t')
        b.to_mesh(t)
        b.free()
        b2 = bmesh.new()
        if not first:
            b2.from_mesh(me)
        b2.from_mesh(t)
        b2.to_mesh(me)
        b2.free()
        bpy.data.meshes.remove(t)
        first = False
    me.transform(Matrix.Translation(CENTER))
    for p in me.polygons:
        p.use_smooth = True
    ob = G['new_obj']('Game_Hair', me)
    end = sum(counts)                                 # the two drills are the last parts: their vertex ranges
    ob['drill_L'] = (end - counts[-1] - counts[-2], end - counts[-1])
    ob['drill_R'] = (end - counts[-1], end)
    return ob


def _strip(G, ob):
    """A garment straight from garment(): drop its shells (one-sided cloth, outline in the game shader)."""
    for md in list(ob.modifiers):
        ob.modifiers.remove(md)
    me = ob.data
    name = ob.name.replace('Boss1_', 'Game_').split('.')[0]
    me.name = name
    bpy.data.objects.remove(ob)
    return G['new_obj'](name, me)


def _bake_hearts(G, suit, img, fabric):
    """Unwrap the fabric faces into the left 3/4 of the atlas and bake the object-space hearts into it."""
    me = suit.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    G['activate'](suit)
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        f.select = f.index in fabric
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.01, scale_to_bounds=True)
    bm = bmesh.from_edit_mesh(me)
    uvl = bm.loops.layers.uv.active
    for f in bm.faces:
        if f.index in fabric:
            for lp in f.loops:
                lp[uvl].uv = (lp[uvl].uv.x * 0.74, lp[uvl].uv.y)
    bmesh.update_edit_mesh(me)
    bpy.ops.object.mode_set(mode='OBJECT')
    bake = hearts_mat('BAKE_hearts', bake=True)
    tex = bake.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = img
    bake.node_tree.nodes.active = tex
    saved = [sl.material for sl in suit.material_slots]
    for sl in suit.material_slots:
        sl.material = bake
    sc = bpy.context.scene
    old = sc.render.engine
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 4
    G['activate'](suit)
    bpy.ops.object.bake(type='EMIT', margin=6, use_clear=True)
    sc.render.engine = old
    for sl, m in zip(suit.material_slots, saved):
        sl.material = m
    bpy.data.materials.remove(bake)


def _paint_patches(G, img):
    px = np.array(img.pixels[:]).reshape(ATLAS, ATLAS, 4)
    q = int(ATLAS * 0.75)
    n = len(PATCHES)
    for i, h in enumerate(PATCHES):                   # row 0 at the top (v = 1)
        y1 = ATLAS - int(ATLAS * i / n)
        y0 = ATLAS - int(ATLAS * (i + 1) / n)
        px[y0:y1, q:, :3] = G['to_srgb'](PK['srgb'](h)[:3])
    px[..., 3] = 1.0
    img.pixels[:] = px.ravel()


def _skin_atlas(G):
    face = bpy.data.images.load(os.path.join(TEX_DIR, 'boss1_face.png'), check_existing=True)
    w, h = face.size
    px = np.array(face.pixels[:]).reshape(h, w, 4)
    skin = G['to_srgb'](PK['srgb'](SKIN)[:3])
    a = px[..., 3:4]
    rgb = px[..., :3] * a + skin * (1 - a)
    out = bpy.data.images.get('boss1_skin_atlas') or bpy.data.images.new('boss1_skin_atlas', w, h)
    out.scale(w, h)
    out.pixels[:] = np.concatenate([rgb, np.ones_like(a)], axis=2).ravel()
    G['save_image'](out, os.path.join(TEX_DIR, 'boss1_skin_atlas.png'))
    return out


def build_game():
    G = load('build_player_game.py')
    for o in list(G['col']().objects):
        bpy.data.objects.remove(o)
    b = _game_body(G)
    G['cut_wrists'](b)
    hl, hr_ = G['hands']()
    hd = G['head']()
    hair = _game_hair(G)
    # garments cut from the low body, exactly like the preview ones (same rules, same push)
    suit = _strip(G, swimsuit(b, [bpy.data.materials['Boss1_Suit'], bpy.data.materials['Boss1_Pink']]))
    coat_ = _strip(G, coat(b, [bpy.data.materials['Boss1_Navy'], bpy.data.materials['Boss1_Gold']]))
    acc = [G['accessory']('Boss1_Cap', 'Game_Cap', decimate=0.55)]
    acc += [G['accessory'](f'Boss1_Bow.{s}', f'Game_Bow.{s}', decimate=0.45) for s in 'LR']
    acc += [G['accessory'](f'Boss1_Epaulette.{s}', f'Game_Epaulette.{s}', decimate=0.6) for s in 'LR']
    low = battle_ring(P='LowRing_', nu=32, nv=10, hull=32, parent=False)
    ring = [G['accessory']('LowRing_Ring', 'Game_Ring')]
    for s in 'LR':
        ring += [G['accessory'](f'LowRing_TurretBase.{s}', f'Game_TurretBase.{s}'),
                 G['accessory'](f'LowRing_Turret.{s}', f'Game_Turret.{s}', decimate=0.7)]
    G['drop_hidden_skin'](b, [suit])
    G['drop_hidden_skin'](b, [coat_], reach=0.04)
    G['drop_head_under_cap'](hd)
    G['tuck_skin'](b, suit)
    G['tuck_skin'](b, suit)
    # one gear atlas: baked hearts on the left, solid colour patches on the right
    old = bpy.data.images.get('boss1_gear_atlas')
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new('boss1_gear_atlas', ATLAS, ATLAS)
    fabric = {p.index for p in suit.data.polygons if p.material_index == 0}
    _uv_by_slot(suit, [WHITE, PINK], keep_slot=0)
    _uv_by_slot(coat_, [NAVY_COAT, GOLD])
    _uv_by_slot(acc[0], [WHITE, NAVY_COAT, GOLD, PINK])
    for o in acc[1:3]:
        _uv_by_slot(o, [PINK])
    for o in acc[3:5]:
        _uv_by_slot(o, [GOLD])
    for o in ring:                                    # ring slots: ring pink, grey, white, hull, chrome, neon
        _uv_by_slot(o, [RING_PINK, RING_GREY, WHITE, HULL_DARK, CHROME, PINK])
    m_skin = G['toon']('Game_Skin', image=_skin_atlas(G))
    m_hair = G['toon']('Game_Hair', hex_=HAIR)
    m_gear = G['toon']('Game_Gear', image=img)
    for o in (b, hl, hr_):
        G['set_mat'](o, m_skin)
        G['flat_uv'](o, G['SKIN_UV'])
    G['set_mat'](hd, m_skin)
    G['set_mat'](hair, m_hair)
    for o in [suit, coat_] + acc + ring:
        G['set_mat'](o, m_gear)
    _bake_hearts(G, suit, img, fabric)                # after the gear material is on (baking earlier came out blank)
    _paint_patches(G, img)
    G['save_image'](img, os.path.join(TEX_DIR, 'boss1_gear_atlas.png'))
    # the turret heads keep their pivot: re-centre on the preview object's origin
    for s in 'LR':
        for n in (f'Game_TurretBase.{s}', f'Game_Turret.{s}'):
            o = bpy.data.objects[n]
            piv = bpy.data.objects[n.replace('Game_', 'LowRing_')].matrix_world.translation.copy()
            o.data.transform(Matrix.Translation(-piv))
            o.location = piv
    for o in list(bpy.data.objects):
        if o.name.startswith('LowRing_'):
            m = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(m)
    obs = [o for o in G['col']().objects if o.type == 'MESH']
    tri = G['tris']
    mats = sorted({sl.material.name for o in obs for sl in o.material_slots})
    return {'tris': {o.name: tri(o) for o in obs}, 'total': sum(tri(o) for o in obs), 'materials': mats}



def game_sheet(path, outline=0.004, **kw):
    """figure_sheet of the game mesh only: preview hidden, render-only outline shells on the game objects."""
    G = load('build_player_game.py')
    game = [o for o in G['col']().objects if o.type == 'MESH']
    root = bpy.data.objects.get('Boss1_Game') or bpy.data.objects.new('Boss1_Game', None)
    if root.name not in G['col']().objects:
        G['col']().objects.link(root)
    for o in game:
        if o.parent is None:
            o.parent = root
    sc = bpy.context.scene
    hidden = [o for o in sc.objects if not o.hide_render and o not in game and o.type == 'MESH']
    om = PK['outline_mat']()
    for o in hidden:
        o.hide_render = True
    for o in game:
        o.data.materials.append(om)
        md = o.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
        md.thickness, md.offset, md.use_flip_normals, md.material_offset = outline, 1, True, 10
    try:
        figure_sheet(path, root_name='Boss1_Game', **kw)
    finally:
        for o in game:
            o.modifiers.remove(o.modifiers['PREVIEW_Outline'])
            o.data.materials.pop()
        for o in hidden:
            o.hide_render = False
    return path



# ================================================================ step 1e: skin to the shared skeleton
# Her skeleton is the player's PlayerSkeleton (same body, same Unity Humanoid names) without the ponytail,
# plus a 4-bone chain down each drill twin tail for spring physics. Weights come from the player's rig:
# appended into the PlayerRigSource collection (PlayerSkeleton, PlayerBlockout_Fused, Player_Head).
PLAYER_BLEND = os.path.join(HERE, 'player.blend')
SOURCE = ('PlayerSkeleton', 'PlayerBlockout_Fused', 'Player_Head')
TAIL_BONES = 4


def player_rig_source():
    missing = [n for n in SOURCE if n not in bpy.data.objects]
    if missing:
        with bpy.data.libraries.load(PLAYER_BLEND, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n in missing]
        col = bpy.data.collections.get('PlayerRigSource') or bpy.data.collections.new('PlayerRigSource')
        if col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
        for o in dst.objects:
            col.objects.link(o)
            o.hide_render = o.hide_viewport = True
    # PlayerSkeleton copies the player's Rigify rig (PlayerRig) through constraints; appending drags that rig
    # and its widgets along. Her skeleton is posed directly, so cut the link and drop the rig.
    sk = bpy.data.objects['PlayerSkeleton']
    for b in sk.pose.bones:
        for c in list(b.constraints):
            b.constraints.remove(c)
    for o in list(bpy.data.objects):
        if o.name.startswith(('PlayerRig', 'WGT-', 'metarig')):
            d, kind = o.data, o.type
            bpy.data.objects.remove(o)
            if d is not None and d.users == 0:
                (bpy.data.armatures if kind == 'ARMATURE' else bpy.data.meshes).remove(d)
    return [bpy.data.objects[n] for n in SOURCE]


def tail_points(side):
    """World points down one twin tail: tie, top of the coil, then evenly down the coil axis (drill() shape)."""
    loc = [Vector((0.095 * side, 0.03, 0.10)), Vector((0.20 * side, 0.06, 0.0))]
    loc += [Vector((0.20 * side, 0.06, -0.46 * k / (TAIL_BONES - 1))) for k in range(1, TAIL_BONES)]
    return [CENTER + p for p in loc]


def tail_name(side, k):
    return f"TwinTail{'L' if side > 0 else 'R'}{k}"


def boss_skeleton():
    G = load('build_player_game.py')
    src = player_rig_source()[0]
    old = bpy.data.objects.get('Boss1Skeleton')
    if old:
        arm = old.data
        bpy.data.objects.remove(old)
        bpy.data.armatures.remove(arm)
    sk = src.copy()
    sk.data = src.data.copy()
    sk.name = sk.data.name = 'Boss1Skeleton'
    sk.animation_data_clear()
    for b in sk.pose.bones:
        for c in list(b.constraints):
            b.constraints.remove(c)
    G['col']().objects.link(sk)
    sk.hide_render = False
    sk.hide_viewport = False
    sk.data.pose_position = 'REST'
    G['activate'](sk)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = sk.data.edit_bones
    for b in [b for b in eb if b.name.startswith('Ponytail')]:
        eb.remove(b)
    inv = sk.matrix_world.inverted()
    for side in (1, -1):
        pts = [inv @ p for p in tail_points(side)]
        parent = eb['Head']
        for k in range(TAIL_BONES):
            b = eb.new(tail_name(side, k + 1))
            b.head, b.tail = pts[k], pts[k + 1]
            b.roll = 0.0
            b.parent = parent
            b.use_connect = k > 0
            b.use_deform = True
            parent = b
    bpy.ops.object.mode_set(mode='OBJECT')
    sk.data.pose_position = 'POSE'
    return sk


def tail_weights(ob, reach=0.16):
    """Drill vertices blend smoothly down their 4 tail bones by how far along the chain they sit (the player's
    ponytail rule); every other hair vertex is rigid to the Head."""
    G = load('build_player_game.py')
    per = [{'Head': 1.0} for _ in ob.data.vertices]
    n = 0
    for side, key in ((1, 'drill_L'), (-1, 'drill_R')):
        pts = tail_points(side)
        lo, hi = ob[key]
        for vi in range(lo, hi):
            p = ob.matrix_world @ ob.data.vertices[vi].co
            best = None
            for i in range(TAIL_BONES):
                a, b = pts[i], pts[i + 1]
                ab = b - a
                t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
                d = (a + ab * t - p).length
                if best is None or d < best[0]:
                    best = (d, i, t)
            d, i, t = best
            s_ = i + t
            if d > reach or s_ < 0.02:
                continue
            w = {'Head': max(0.0, 1.0 - s_ / 0.5)}
            for k in range(TAIL_BONES):
                w[tail_name(side, k + 1)] = max(0.0, 1.0 - abs(s_ - (k + 0.5)))
            per[vi] = w
            n += 1
    G['set_weights'](ob, per)
    return n


def skin_game():
    G = load('build_player_game.py')
    _, fused, phead = player_rig_source()
    sk = boss_skeleton()
    O = bpy.data.objects
    rep = {}
    for n in ('Game_Body', 'Game_Suit', 'Game_Coat', 'Game_Epaulette.L', 'Game_Epaulette.R'):
        rep[n] = G['transfer_weights'](fused, O[n], skip=('ARMATURE', 'SOLIDIFY', 'SUBSURF', 'CORRECTIVE_SMOOTH'))
    rep['Game_Head'] = G['transfer_weights'](phead, O['Game_Head'], skip=('ARMATURE', 'SOLIDIFY', 'SUBSURF'))
    for side in 'LR':
        rep[f'Game_Hand.{side}'] = G['auto_weights'](O[f'Game_Hand.{side}'], sk)
    rep['tail_verts'] = tail_weights(O['Game_Hair'])
    for n in ('Game_Cap', 'Game_Bow.L', 'Game_Bow.R'):
        rep[n] = G['rigid_weights'](O[n], 'Head')
    skinned = [n for n in rep if n.startswith('Game_')] + ['Game_Hair']
    bones = {b.name for b in sk.data.bones}
    for n in skinned:                                 # weights on bones she lacks (the ponytail) go to the Head
        o = O[n]
        stray = [g for g in o.vertex_groups if g.name not in bones]
        if stray:
            per = G['read_weights'](o)
            for w in per:
                for g in stray:
                    if g.name in w:
                        w['Head'] = w.get('Head', 0.0) + w.pop(g.name)
            G['set_weights'](o, per)
    for n in skinned:
        o = O[n]
        o.parent = None
        for m in [m for m in o.modifiers if m.type == 'ARMATURE']:   # auto weights adds its own: keep one
            o.modifiers.remove(m)
        G['bind_to'](o, sk)
    # the ring and turrets stay rigid props under the boss root, not skinned
    rep['unweighted'] = {n: sum(1 for v in O[n].data.vertices if not v.groups) for n in skinned}
    rep['max_influences'] = max(len(v.groups) for n in skinned for v in O[n].data.vertices)
    return rep


# ================================================================ step 1f: intro power pose, export
def _aim(sk, name, d):
    """Turn a pose bone about its head so it points along world direction d."""
    bpy.context.view_layer.update()
    pb = sk.pose.bones[name]
    M = sk.matrix_world @ pb.matrix
    cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    h = M.translation.copy()
    pb.matrix = sk.matrix_world.inverted() @ (Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M)
    bpy.context.view_layer.update()


def _turn(sk, name, axis, deg):
    """Turn a pose bone about its head around a world axis."""
    bpy.context.view_layer.update()
    pb = sk.pose.bones[name]
    M = sk.matrix_world @ pb.matrix
    h = M.translation.copy()
    R = Matrix.Rotation(math.radians(deg), 4, axis)
    pb.matrix = sk.matrix_world.inverted() @ (Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M)
    bpy.context.view_layer.update()


def rest_pose(sk=None):
    sk = sk or bpy.data.objects['Boss1Skeleton']
    for b in sk.pose.bones:
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1, 0, 0, 0)
        b.location = (0, 0, 0)
        b.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def curl(side, fingers, angles, sk=None):
    """Bend finger joints about their local X axis (proximal, intermediate, distal)."""
    from mathutils import Quaternion
    sk = sk or bpy.data.objects['Boss1Skeleton']
    for f in fingers:
        for seg, deg in zip(('Proximal', 'Intermediate', 'Distal'), angles):
            pb = sk.pose.bones[f'{side}{f}{seg}']
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(deg))
    bpy.context.view_layer.update()


def intro_pose():
    """'Fleet, open fire!': right arm thrown out at the player, left hand at the cap brim, chest up, chin up,
    a smug head tilt (a quiet nod to a dramatic manga stance, nothing copied)."""
    sk = bpy.data.objects['Boss1Skeleton']
    rest_pose(sk)
    _turn(sk, 'Spine', 'Z', 12)                        # turn toward her left, shoulder leads the point
    _turn(sk, 'Chest', 'X', -6)                        # chest up and back
    _turn(sk, 'UpperChest', 'Y', -4)
    # a finger-point at the player, not a flat raised palm: arm near level and a little bent, palm turned in,
    # index finger out and the rest curled
    _aim(sk, 'RightUpperArm', (-0.55, -0.80, 0.08))
    _aim(sk, 'RightLowerArm', (-0.25, -0.96, 0.14))
    _aim(sk, 'RightHand', (-0.20, -0.97, 0.12))
    hand = sk.pose.bones['RightHand']
    _turn(sk, 'RightHand', (sk.matrix_world.to_3x3() @ (hand.tail - hand.head)).normalized(), -80)
    curl('Right', ('Middle', 'Ring', 'Little'), (75, 85, 60))
    curl('Right', ('Thumb',), (25, 35, 30))
    _aim(sk, 'LeftUpperArm', (0.70, -0.05, 0.62))
    bpy.context.view_layer.update()
    pb = sk.pose.bones['LeftLowerArm']
    elbow = sk.matrix_world @ pb.head
    brim = CENTER + Vector((0.075, -0.10, 0.085))
    _aim(sk, 'LeftLowerArm', brim - elbow)
    _aim(sk, 'LeftHand', (brim - elbow).normalized() + Vector((0, -0.3, 0.2)))
    _turn(sk, 'Head', 'X', -8)                          # chin up
    _turn(sk, 'Head', 'Y', 7)                           # head tilt
    _turn(sk, 'Head', 'Z', -10)                         # looking down her pointing arm
    _turn(sk, 'TwinTailL1', 'Y', -14)                   # drills flare out with the motion
    _turn(sk, 'TwinTailR1', 'Y', 10)
    _turn(sk, 'TwinTailL3', 'Y', 8)
    _turn(sk, 'TwinTailR3', 'Y', -6)
    return sk


def game_shot(path, cam_pos, target, lens=50, size=(1000, 1250), outline=0.004):
    """Perspective toon render of the game mesh (preview hidden, render-only outline shells)."""
    G = load('build_player_game.py')
    sc = bpy.context.scene
    game = [o for o in G['col']().objects if o.type == 'MESH']
    hidden = [o for o in sc.objects if not o.hide_render and o not in game and o.type == 'MESH']
    om = PK['outline_mat']()
    for o in hidden:
        o.hide_render = True
    for o in game:
        o.data.materials.append(om)
        md = o.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
        md.thickness, md.offset, md.use_flip_normals, md.material_offset = outline, 1, True, 10
    cam = bpy.data.objects.new('ShotCam', bpy.data.cameras.new('ShotCam'))
    sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = cam_pos
    cam.rotation_euler = (Vector(target) - Vector(cam_pos)).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('ShotSun', bpy.data.lights.new('ShotSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.use_shadow = 4, 0.0, False
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    w = bpy.data.worlds.get('Boss1_World') or bpy.data.worlds.new('Boss1_World')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = PK['srgb']('#9FD8EF')
    w.node_tree.links.new(bg.outputs[0], w.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
    sc.world = w
    sc.camera = cam
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        for o in game:
            o.modifiers.remove(o.modifiers['PREVIEW_Outline'])
            o.data.materials.pop()
        for o in hidden:
            o.hide_render = False
        for o in (cam, sun):
            bpy.data.objects.remove(o)
    return path


UNITY_DIR = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Characters', 'Boss1')
FBX_PATH = os.path.join(UNITY_DIR, 'Boss1.fbx')
TEXTURES = ('boss1_skin_atlas.png', 'boss1_gear_atlas.png')
PROPS = ('Game_Ring', 'Game_TurretBase.L', 'Game_Turret.L', 'Game_TurretBase.R', 'Game_Turret.R')


def export_fbx():
    """One FBX: Boss1Skeleton (rest pose) + one skinned mesh 'Boss1' (3 materials) + the rigid ring props
    (Ring, TurretBase.L/R with their yaw heads Turret.L/R as children, pivots at their origins)."""
    import shutil
    os.makedirs(os.path.join(UNITY_DIR, 'Textures'), exist_ok=True)
    for t in TEXTURES:
        shutil.copy2(os.path.join(TEX_DIR, t), os.path.join(UNITY_DIR, 'Textures', t))
    G = load('build_player_game.py')
    sk = bpy.data.objects['Boss1Skeleton']
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    old_pos = sk.data.pose_position
    sk.data.pose_position = 'REST'
    sk_parent = sk.parent
    sk.parent = None
    skinned = [o for o in G['col']().objects if o.type == 'MESH' and o.name not in PROPS]
    copies = []
    for o in skinned + [bpy.data.objects[n] for n in PROPS]:
        c = o.copy()
        c.data = o.data.copy()
        c.parent = None
        c.matrix_world = o.matrix_world.copy()
        bpy.context.scene.collection.objects.link(c)
        for m in list(c.modifiers):
            if m.type != 'ARMATURE':
                c.modifiers.remove(m)
        copies.append(c)
    body_copies, prop_copies = copies[:len(skinned)], copies[len(skinned):]
    bpy.ops.object.select_all(action='DESELECT')
    for c in body_copies:
        c.select_set(True)
    bpy.context.view_layer.objects.active = body_copies[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = 'Boss1_Mesh'
    ob.modifiers[0].object = sk
    tri_md = ob.modifiers.new('Tri', 'TRIANGULATE')    # Unity drops self-intersecting n-gons from the garment cuts
    tri_md.quad_method, tri_md.ngon_method = 'BEAUTY', 'BEAUTY'
    ob.parent = sk
    for c, n in zip(prop_copies, PROPS):
        c.name = c.data.name = n.replace('Game_', '')
    props = {c.name: c for c in prop_copies}
    for s in 'LR':                                    # turret head under its base, keeping its place
        h, b = props[f'Turret.{s}'], props[f'TurretBase.{s}']
        mw = h.matrix_world.copy()
        h.parent = b
        h.matrix_world = mw
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in [sk, ob] + prop_copies:
            o.select_set(True)
        bpy.context.view_layer.objects.active = sk
        bpy.ops.export_scene.fbx(
            filepath=FBX_PATH, use_selection=True, object_types={'ARMATURE', 'MESH'},
            apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
            axis_forward='-Z', axis_up='Y', bake_space_transform=False,
            use_mesh_modifiers=True, mesh_smooth_type='FACE', use_tspace=False,
            add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
            use_armature_deform_only=False, armature_nodetype='NULL',   # every bone: the leg bones move no
            bake_anim=False, path_mode='STRIP', embed_textures=False)          # vertices but Humanoid needs them
        tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
        stats = {'fbx': FBX_PATH, 'boss_tris': tri(ob), 'props_tris': sum(tri(c) for c in prop_copies),
                 'materials': [s.material.name for s in ob.material_slots], 'groups': len(ob.vertex_groups),
                 'props': sorted(props)}
    finally:
        for o in [ob] + prop_copies:
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        sk.parent = sk_parent
        sk.data.pose_position = old_pos
    return stats
