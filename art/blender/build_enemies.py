# Builds the enemies in art/blender/enemies.blend: saucer drone, flamingo float, beach-ball turret.
# Run inside Blender: ns = {'__file__': r'...\build_enemies.py'}; exec(open(ns['__file__'], encoding='utf-8').read(), ns)
#   ns['saucer']()          build (or rebuild) the saucer
#   ns['render'](path)      toon preview: game camera + 3/4 hero view, side by side
#   ns['export']('Saucer')  FBX into unity/Assets/_Game/Art/Enemies/
# Rules (art/ART_BIBLE.md): enemy <= 1.5k tris, flat colours, 1 unit = 1 m, origin at centre.
# Sizes follow the browser version (index.html mkEnemy), which the Unity placeholders copy 1:1.
# The side facing the player is +Y in Blender (-Z in Unity, where enemies fly in from +Z).
# Preview: one toon material per colour slot. Export: the slot colours become a linear vertex-colour
# attribute and every face shares one material, so Unity draws each enemy with Toon_VertexColour.
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT_DIR = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Enemies')

_pk = {'__file__': os.path.join(HERE, 'build_pickups.py')}
exec(open(_pk['__file__'], encoding='utf-8').read(), _pk)
srgb, toon_mat, outline_mat, lathe, finish = (_pk[n] for n in ('srgb', 'toon_mat', 'outline_mat', 'lathe', 'finish'))

# palette (art bible + the browser saucer)
HULL = '#2C2350'      # dark violet metal
DECK = '#8A5CFF'      # violet accent
RIM = '#FF3D8B'       # hero pink neon band
DOME = '#FF5FA8'      # candy pink glass
CHROME = '#DFE6F0'
EYE_W = '#FFFFFF'
EYE_P = '#1B1036'     # outline violet
BULB_A = '#52F2FF'
BULB_B = '#FFE14D'


def mats(*hexes):
    return [toon_mat('Enemy_' + h.lstrip('#'), h) for h in hexes]


def ellipsoid(bm, centre, radii, slot, u=10, v=6, rot=Matrix()):
    s = bmesh.new()
    bmesh.ops.create_uvsphere(s, u_segments=u, v_segments=v, radius=1.0)
    m = Matrix.Translation(centre) @ rot @ Matrix.Diagonal((*radii, 1.0))
    bmesh.ops.transform(s, matrix=m, verts=s.verts)
    _merge(bm, s, slot)


def disc(bm, centre, normal, rx, ry, depth, slot, n=14):
    """Flat elliptical button (a thin lathe) facing `normal`."""
    s = bmesh.new()
    lathe(s, [(0, depth), (1, depth), (1, 0), (0, 0)], n)
    up = Vector(normal).normalized()
    rot = up.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.transform(s, matrix=Matrix.Translation(centre) @ rot @ Matrix.Diagonal((rx, ry, 1, 1)), verts=s.verts)
    _merge(bm, s, slot)


def _merge(bm, src, slot):
    for f in src.faces:
        f.material_index = slot
    me = bpy.data.meshes.new('tmp')
    src.to_mesh(me)
    src.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


# ---------------------------------------------------------------- saucer
SEGS = 24
HULL_PROFILE = [            # (r, z), bottom pole to top pole; browser lathe with a neon band at the equator
    (0.0, -0.65), (0.8, -0.55), (1.45, -0.27), (1.70, -0.10),
    (1.80, -0.04), (1.80, 0.05), (1.72, 0.12),                 # pink band (rings 3..6)
    (1.2, 0.30), (0.55, 0.42), (0.0, 0.45),
]
DOME_PROFILE = [(0.60, 0.33), (0.60, 0.46), (0.52, 0.63), (0.34, 0.76), (0.0, 0.81)]
DOME_C, DOME_R, DOME_H = Vector((0, 0, 0.33)), 0.60, 0.48


def dome_point(elev_deg, az_deg=90.0, lift=0.0):
    """Point on the dome surface; az 90 = +Y (towards the player). Returns (point, normal)."""
    e, a = math.radians(elev_deg), math.radians(az_deg)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    p = DOME_C + Vector((d.x * DOME_R, d.y * DOME_R, d.z * DOME_H))
    n = Vector((d.x / DOME_R, d.y / DOME_R, d.z / DOME_H)).normalized()
    return p + n * lift, n


def saucer():
    M = mats(HULL, DECK, RIM, DOME, CHROME, EYE_W, EYE_P, BULB_A, BULB_B)
    HULL_, DECK_, RIM_, DOME_, CHR_, EW, EP, BA, BB = range(len(M))

    bm = bmesh.new()
    # hull: dark belly, pink neon band, violet deck ring, dark top
    band = {3: RIM_, 4: RIM_, 5: RIM_}
    lathe(bm, HULL_PROFILE, SEGS, mat_of=lambda i, k: band.get(i, DECK_ if i == 6 else HULL_))
    # dome, with a cute single eye looking at the player
    lathe(bm, DOME_PROFILE, SEGS, twist=[0.5] * len(DOME_PROFILE), mat_of=lambda i, k: DOME_)
    p, n = dome_point(34, lift=0.004)
    disc(bm, p, n, 0.27, 0.21, 0.025, EW, n=16)
    p, n = dome_point(33, lift=0.030)
    disc(bm, p, n, 0.12, 0.14, 0.02, EP, n=12)
    p, n = dome_point(42, az_deg=103, lift=0.052)
    disc(bm, p, n, 0.045, 0.045, 0.01, EW, n=8)
    # deck bulbs, alternating aqua and sunshine (read from the high game camera)
    for k in range(6):
        a = math.radians(30 + k * 60)
        ellipsoid(bm, Vector((1.05 * math.cos(a), 1.05 * math.sin(a), 0.36)), (0.09, 0.09, 0.06),
                  BA if k % 2 == 0 else BB, u=8, v=4)
    # rotor mast
    s = bmesh.new()
    lathe(s, [(0.0, 0.78), (0.07, 0.78), (0.06, 0.86), (0.0, 0.86)], 8)
    _merge(bm, s, CHR_)
    body = finish('Saucer', bm, M, (0, 0, 0), crease_deg=35)

    # rotor: its own object so Unity can spin it (Enemy.Spinner), origin at the hub
    rb = bmesh.new()
    ellipsoid(rb, Vector((0, 0, 0)), (0.16, 0.16, 0.10), CHR_, u=10, v=5)
    for i in range(3):
        a = math.radians(30 + i * 120)          # at rest no blade covers the eye
        rot = Matrix.Rotation(a, 4, 'Z')
        ellipsoid(rb, rot @ Vector((0.70, 0, 0)), (0.62, 0.19, 0.035), CHR_, u=8, v=4, rot=rot)
        ellipsoid(rb, rot @ Vector((1.33, 0, 0)), (0.13, 0.15, 0.045), RIM_, u=8, v=4, rot=rot)
    rotor = finish('Saucer_Rotor', rb, M, (0, 0, 0.90), crease_deg=35)
    rotor.parent = body
    return {'saucer_tris': tris(body), 'rotor_tris': tris(rotor), 'total': tris(body) + tris(rotor)}


# ---------------------------------------------------------------- shared shapes
def torus(bm, R, r, nu, nv, z, mat_of):
    """Ring around Z at height z. mat_of(i_around, j_tube) -> slot."""
    rings = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        c, s_ = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(((R + r * math.cos(2 * math.pi * j / nv)) * c,
                                    (R + r * math.cos(2 * math.pi * j / nv)) * s_,
                                    z + r * math.sin(2 * math.pi * j / nv))) for j in range(nv)])
    for i in range(nu):
        A, B = rings[i], rings[(i + 1) % nu]
        for j in range(nv):
            j2 = (j + 1) % nv
            f = bm.faces.new((A[j], B[j], B[j2], A[j2]))
            f.material_index = mat_of(i, j)


def _catmull(pts, t):
    n = len(pts) - 1
    x = min(t * n, n - 1e-6)
    i = int(x)
    u = x - i
    p0, p1, p2, p3 = (Vector(pts[max(0, min(n, k))]) for k in (i - 1, i, i + 1, i + 2))
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def tube(bm, pts, radius, seg, sides, slot_of):
    """Closed tube along a Catmull-Rom curve. radius(t), slot_of(t) with t in 0..1 along the curve."""
    cs = [_catmull(pts, i / seg) for i in range(seg + 1)]
    rings = []
    side = None
    for i, c in enumerate(cs):
        tan = (cs[min(i + 1, seg)] - cs[max(i - 1, 0)]).normalized()
        if side is None:                                   # first frame: side axis = X (curves here lie in YZ)
            side = Vector((1, 0, 0)) - tan * tan.x
        else:                                              # parallel transport: no twist along the curve
            side = side - tan * side.dot(tan)
        side.normalize()
        nrm = side.cross(tan).normalized()
        r = radius(i / seg)
        rings.append([bm.verts.new(c + (side * math.cos(2 * math.pi * k / sides) + nrm * math.sin(2 * math.pi * k / sides)) * r)
                      for k in range(sides)])
    for i in range(seg):
        A, B = rings[i], rings[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides
            f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
            f.material_index = slot_of((i + 0.5) / seg)
    for ring, c, t in ((rings[0], cs[0], 0.0), (rings[-1], cs[-1], 1.0)):    # pole caps
        pole = bm.verts.new(c)
        for k in range(sides):
            f = bm.faces.new((ring[k], ring[(k + 1) % sides], pole))
            f.material_index = slot_of(t)


# ---------------------------------------------------------------- flamingo float
# Browser mkEnemy(1), three.js (x, y, z) -> Blender (x, z, y): head and beak face the player (+Y).
FL_PINK = '#FF6FB1'
FL_WHITE = '#FFFFFF'
FL_BEAK = '#FFF3E0'
FL_DARK = '#1B1036'
FL_BLUSH = '#FF3D8B'
FL_STRIPE = '#FF3D8B'   # deeper hero pink, so the body reads apart from the ring


def flamingo():
    M = mats(FL_PINK, FL_WHITE, FL_BEAK, FL_DARK, FL_BLUSH, FL_STRIPE)
    PINK, WHITE, BEAK, DARK, BLUSH, STRIPE = range(len(M))
    bm = bmesh.new()
    # float ring: 12 pink and 12 white stripes
    torus(bm, 2.1, 0.6, 24, 6, -0.5, lambda i, j: STRIPE if i % 2 == 0 else WHITE)
    # body, folded wings, tail
    ellipsoid(bm, Vector((0, -0.2, 0.35)), (1.25, 1.7, 0.95), PINK, u=12, v=7)
    for k in (-1, 1):
        rot = Matrix.Rotation(-k * 0.5, 4, 'Y')
        ellipsoid(bm, Vector((k * 1.05, -0.3, 0.55)), (0.35, 1.2, 0.55), PINK, u=8, v=5, rot=rot)
    tube(bm, [(0, -1.5, 0.6), (0, -2.05, 1.0), (0, -2.3, 1.3)], lambda t: 0.45 * (1 - t) + 0.05, 4, 6, lambda t: PINK)
    # neck, head
    tube(bm, [(0, 1.1, 0.8), (0, 1.6, 1.8), (0, 0.9, 2.7), (0, 1.0, 3.5), (0, 1.5, 3.85)],
         lambda t: 0.42 - 0.18 * t, 12, 7, lambda t: PINK)
    ellipsoid(bm, Vector((0, 1.55, 3.85)), (0.5, 0.55, 0.46), PINK, u=10, v=6)
    # beak: cream, dark tip
    tube(bm, [(0, 1.9, 3.85), (0, 2.45, 3.65), (0, 2.62, 3.3), (0, 2.55, 3.08)],
         lambda t: 0.21 * (1 - t) + 0.04, 6, 6, lambda t: DARK if t > 0.72 else BEAK)
    # big anime eyes with a highlight, and blush
    for k in (-1, 1):
        ellipsoid(bm, Vector((k * 0.38, 1.70, 4.00)), (0.16, 0.14, 0.18), WHITE, u=8, v=5)
        ellipsoid(bm, Vector((k * 0.42, 1.80, 4.00)), (0.085, 0.06, 0.11), DARK, u=6, v=4)
        ellipsoid(bm, Vector((k * 0.40, 1.85, 4.06)), (0.03, 0.02, 0.03), WHITE, u=6, v=3)
        disc(bm, Vector((k * 0.36, 1.86, 3.73)), (k * 0.35, 1, -0.1), 0.11, 0.07, 0.01, BLUSH, n=10)
    ob = finish('Flamingo', bm, M, (0, 0, 0), crease_deg=65)      # soft inflatable: smooth across segments
    return {'tris': tris(ob)}


# ---------------------------------------------------------------- beach-ball turret
# Browser mkEnemy(2): chrome bowl, chrome ring around the ball, twin cannons with yellow neon muzzles;
# the ball (6 panels pink/white/sky/white/sunshine/white, white caps) spins, so it is its own object.
BB_PANELS = ('#FF3D8B', '#FFFFFF', '#40C8FF', '#FFFFFF', '#FFE14D', '#FFFFFF')
BB_CHROME = '#DFE6F0'
BB_BASE = '#8A5CFF'
BB_NEON = '#FFE14D'
BB_EYE_W = '#FFFFFF'
BB_DARK = '#1B1036'


def turret():
    M = mats(BB_CHROME, BB_BASE, BB_NEON, BB_EYE_W, BB_DARK, *dict.fromkeys(BB_PANELS))
    CHR, BASE, NEON, EW, DARK = range(5)
    panel_slot = {h: 5 + i for i, h in enumerate(dict.fromkeys(BB_PANELS))}

    bm = bmesh.new()
    # bowl: violet underside, chrome lip and top
    lathe(bm, [(0, -2.6), (2.0, -2.6), (2.1, -2.3), (1.4, -1.9), (0.6, -1.6), (0, -1.6)], 20,
          mat_of=lambda i, k: BASE if i < 2 else CHR)
    # chrome ring around the ball's middle
    torus(bm, 2.45, 0.14, 24, 5, 0.0, lambda i, j: CHR)
    # twin cannons pointing at the player (+Y), neon muzzle rings
    to_y = Matrix.Rotation(math.radians(-90), 4, 'X')           # lathe axis Z -> +Y
    for k in (-1, 1):
        c = bmesh.new()
        lathe(c, [(0, 1.9), (0.26, 1.9), (0.20, 4.1), (0.13, 4.1), (0.13, 3.9), (0, 3.9)], 10)
        bmesh.ops.transform(c, matrix=Matrix.Translation((k * 0.6, 0, -0.2)) @ to_y, verts=c.verts)
        _merge(bm, c, CHR)
        t = bmesh.new()
        torus(t, 0.21, 0.07, 12, 4, 0.0, lambda i, j: NEON)
        bmesh.ops.transform(t, matrix=Matrix.Translation((k * 0.6, 4.1, -0.2)) @ to_y, verts=t.verts)
        _merge(bm, t, NEON)
    # grumpy-cute eyes on the ring, above the cannons
    for k in (-1, 1):
        ctr = Vector((k * 0.52, 2.62, 0.38))
        disc(bm, ctr, (k * 0.2, 1, 0.15), 0.34, 0.28, 0.03, EW, n=14)
        disc(bm, ctr + Vector((k * -0.05, 0.035, -0.04)), (k * 0.2, 1, 0.15), 0.14, 0.17, 0.02, DARK, n=10)
        brow = Matrix.Rotation(math.radians(k * 18), 4, 'Y')       # inner ends down: a cute scowl
        ellipsoid(bm, ctr + Vector((0, 0.03, 0.38)), (0.36, 0.06, 0.07), DARK, u=8, v=3, rot=brow)
    body = finish('BeachBallTurret', bm, M, (0, 0, 0), crease_deg=35)

    # the ball: 18 around (3 per panel) x 10 rings, white caps
    b = bmesh.new()
    nu, nv, R = 18, 10, 2.2
    lathe(b, [(R * math.sin(math.pi * j / nv), -R * math.cos(math.pi * j / nv)) for j in range(nv + 1)], nu,
          mat_of=lambda i, k: panel_slot['#FFFFFF'] if i in (0, nv - 1) else panel_slot[BB_PANELS[k // 3]])
    ball = finish('BeachBall', b, M, (0, 0, 0), crease_deg=40)
    ball.parent = body
    return {'body_tris': tris(body), 'ball_tris': tris(ball), 'total': tris(body) + tris(ball)}


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ---------------------------------------------------------------- preview render
def render(path, name='Saucer', size=(900, 700), bg='#9FD8EF', scale=1.0, aim_z=0.1):
    """Toon preview: the game's high camera (left) and a 3/4 hero view (right), composited side by side."""
    import numpy as np
    sc = bpy.context.scene
    target = bpy.data.objects[name]
    for o in list(bpy.data.objects):
        if o.name.startswith('Prev'):
            bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        top = o
        while top.parent:
            top = top.parent
        o.hide_render = top != target
    cam = bpy.data.objects.new('PrevCam', bpy.data.cameras.new('PrevCam'))
    sun = bpy.data.objects.new('PrevSun', bpy.data.lights.new('PrevSun', 'SUN'))
    for o in (cam, sun):
        sc.collection.objects.link(o)
    sun.data.energy, sun.data.angle = 4, 0.0
    sun.rotation_euler = (math.radians(45), 0, math.radians(150))
    sc.camera = cam
    cam.data.lens = 60
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = srgb(bg)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    tiles = []
    tmp = os.path.join(os.path.dirname(path), '_tile.png')
    for pos in ((0, 7.5, 9.0), (6.5, 6.0, 2.4)):      # game camera (high, from the player's side); hero 3/4
        cam.location = Vector(pos) * scale + Vector((0, 0, aim_z - 0.1))
        d = Vector((0, 0, aim_z)) - cam.location
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp, check_existing=False)
        tiles.append(np.array(im.pixels[:], dtype=np.float32).reshape(size[1], size[0], 4))
        bpy.data.images.remove(im)
    os.remove(tmp)
    sheet = np.concatenate(tiles, axis=1)
    out = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw, out.file_format = path, 'PNG'
    out.save()
    bpy.data.images.remove(out)
    for o in (cam, sun):
        bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        o.hide_render = False
    return path


# ---------------------------------------------------------------- export
def _flat_copy(src, mat):
    """Mesh copy with slot colours baked into a linear 'Col' attribute and one material."""
    me = src.data.copy()
    cols = [m.diffuse_color[:] if m else (1, 1, 1, 1) for m in me.materials]   # toon_mat stores linear base here
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for poly in me.polygons:
        c = cols[poly.material_index]
        for li in poly.loop_indices:
            attr.data[li].color = c
    me.materials.clear()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.material_index = 0
    ob = bpy.data.objects.new(src.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = src.matrix_world
    return ob


def export(name='Saucer'):
    os.makedirs(OUT_DIR, exist_ok=True)
    mat = bpy.data.materials.get('Enemy_VertexColour') or bpy.data.materials.new('Enemy_VertexColour')
    root = bpy.data.objects[name]
    parts = [root] + [c for c in root.children_recursive if c.type == 'MESH']
    saved = {o: o.name for o in parts}
    for o in parts:
        o.name = o.name + '_src'
    copies = {}
    try:
        for o in parts:
            copies[o] = _flat_copy(o, mat)
            copies[o].name = saved[o]
        for o, c in copies.items():
            if o.parent in copies:
                c.parent = copies[o.parent]
                c.matrix_parent_inverse = Matrix()
                c.location = o.location
        bpy.ops.object.select_all(action='DESELECT')
        for c in copies.values():
            c.select_set(True)
        bpy.context.view_layer.objects.active = copies[root]
        path = os.path.join(OUT_DIR, name + '.fbx')
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={'MESH'},
            apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
            axis_forward='-Z', axis_up='Y', bake_space_transform=True,
            use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=False,
            colors_type='LINEAR', add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
        result = {'fbx': path, 'tris': sum(tris(c) for c in copies.values()), 'objects': [c.name for c in copies.values()]}
    finally:
        for c in copies.values():
            me = c.data
            bpy.data.objects.remove(c)
            bpy.data.meshes.remove(me)
        for o, n in saved.items():
            o.name = n
    return result
