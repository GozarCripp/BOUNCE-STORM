# Builds the beach scenery in art/blender/scenery.blend: dune islands (step a), palms (b), props (c).
# Run inside Blender: ns = {'__file__': r'...\build_scenery.py'}; exec(open(ns['__file__'], encoding='utf-8').read(), ns)
#   ns['build_islands']()    the three islands of index.html (ISL), with grass, rocks, tufts and starfish
#   ns['render'](path)       toon preview: the game's high camera + a low 3/4 view, side by side
# Sizes are the browser's units (1 unit = 1 m), so Scenery.cs places them unchanged:
#   browser x -> Blender x, browser z -> Blender -y, browser y -> Blender z.
# The dune height is the browser's: h(x, z) = (sqrt(1 - (x/rx)^2 - (z/rz)^2))^1.3 * ht - 0.75 (isH),
# so palms and props planted with that formula sit on the sand.
# Colours go in a 'Col' corner attribute (sRGB hex -> linear) on one material: Unity draws them with
# Toon_VertexColour, like the enemies. Faces carry flat colour zones (wet sand, dry sand, grass) for
# the toon look; the browser blended them.
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))

_pk = {'__file__': os.path.join(HERE, 'build_pickups.py')}
exec(open(_pk['__file__'], encoding='utf-8').read(), _pk)
srgb, outline_mat, SHADOW = _pk['srgb'], _pk['outline_mat'], _pk['SHADOW']

# palette (art bible: sand #F2DEAE; candy-saturated, no muddy browns)
SAND = '#F2DEAE'
SAND_WET = '#D9B77E'     # the browser's wet band, lifted out of brown
GRASS = '#5FD13A'
GRASS_DARK = '#3FA62E'
ROCK = '#9C93B8'         # lilac-grey stone, reads on day and night water
ROCK_TOP = '#C2BBD8'
STAR = '#FF7AC8'
SHELL = '#FFF1E0'
WATER = '#52C8FF'

# index.html ISL: browser x, scroll phase, radii, height
ISL = [dict(x=9.5, ph=0, rx=7.0, rz=10.5, ht=2.4),
       dict(x=38.5, ph=75, rx=7.5, rz=10.0, ht=2.2),
       dict(x=46.0, ph=37, rx=3.0, rz=3.6, ht=1.4)]


def n01(x, y, seed=0.0):
    """Smooth value noise in [0, 1] (the browser's vn2 stand-in)."""
    return max(0.0, min(1.0, 0.5 + 0.5 * noise.noise(Vector((x, y, seed * 1.37)))))


def isH(d, x, z):
    """The browser's island height at browser (x, z): palms and props stand on this."""
    q = max(0.0, 1 - (x / d['rx']) ** 2 - (z / d['rz']) ** 2)
    return math.sqrt(q) ** 1.3 * d['ht'] - 0.75


# ---------------------------------------------------------------- materials
def vcol_mat(name='Scenery_VertexColour', edge=0.3):
    """Preview toon material that reads the 'Col' attribute (the export keeps the name for Unity's remap)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, tuple(0.45 + 0.55 * SHADOW[i] for i in range(3)) + (1,)
    e[1].position, e[1].color = edge, (1, 1, 1, 1)
    col = nt.nodes.new('ShaderNodeVertexColor')
    col.layer_name = 'Col'
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type, mix.blend_type = 'RGBA', 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['A'])
    nt.links.new(col.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def scenery_col():
    c = bpy.data.collections.get('Scenery')
    if c is None:
        c = bpy.data.collections.new('Scenery')
        bpy.context.scene.collection.children.link(c)
    return c


def finish(name, bm, face_hex, parent=None, loc=(0, 0, 0), outline=0.03, smooth_deg=35):
    """bmesh -> object with per-face colours (face_hex: BMFace -> hex) in 'Col', one vcol material and a preview outline."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        lf = e.link_faces
        e.smooth = len(lf) == 2 and lf[0].normal.angle(lf[1].normal, 0) < math.radians(smooth_deg)
    old = bpy.data.objects.get(name)
    if old:
        for c in list(old.children_recursive):
            bpy.data.objects.remove(c)
        bpy.data.objects.remove(old)
    me = bpy.data.meshes.new(name)
    hexes = [face_hex[f] for f in bm.faces]
    bm.to_mesh(me)
    bm.free()
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for poly in me.polygons:
        c = srgb(hexes[poly.index])
        for li in poly.loop_indices:
            attr.data[li].color = c
    me.materials.append(vcol_mat())
    me.materials.append(outline_mat())
    ob = bpy.data.objects.new(name, me)
    scenery_col().objects.link(ob)
    ob.parent = parent
    ob.location = loc
    if outline:
        md = ob.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
        md.thickness, md.offset, md.use_flip_normals, md.material_offset = outline, 1, True, 1
    return ob


# ---------------------------------------------------------------- island body
def island_body(d, seed, rings=13, segs=56, skirt=0.9):
    """The browser's dune (islGeo): a squashed hemisphere with noisy height and rim, plus a skirt under
    the waterline so waves never show a gap. Colour zones per face: wet band, dry sand, grass patches."""
    rx, rz, ht = d['rx'], d['rz'], d['ht']
    bm = bmesh.new()
    rows = []
    for j in range(rings + 1):               # j = 0 rim ... rings = top
        y = j / rings                        # the browser's sphere height parameter
        ring_r = math.sqrt(max(0.0, 1 - y * y))
        row = []
        n_seg = segs if j < rings else 1
        for i in range(n_seg):
            a = i / segs * math.tau
            x, z = math.cos(a) * ring_r, math.sin(a) * ring_r
            n = n01(x * 2.5 + seed, z * 2.5, seed) * 0.6 + n01(x * 6 + seed, z * 6 - seed, seed + 3) * 0.4
            ny = y ** 1.3 * ht * (0.75 + 0.5 * n) - 0.7
            e = 1 + (n - 0.5) * 0.14 * (1 - y)
            row.append(bm.verts.new((x * rx * e, -z * rz * e, ny)))
        rows.append(row)
    skirt_row = [bm.verts.new((v.co.x * 1.04, v.co.y * 1.04, -0.7 - skirt)) for v in rows[0]]
    faces = []
    for i in range(segs):
        i2 = (i + 1) % segs
        faces.append(bm.faces.new((skirt_row[i], skirt_row[i2], rows[0][i2], rows[0][i])))
    for j in range(rings - 1):
        for i in range(segs):
            i2 = (i + 1) % segs
            faces.append(bm.faces.new((rows[j][i], rows[j][i2], rows[j + 1][i2], rows[j + 1][i])))
    top = rows[rings][0]
    for i in range(segs):
        faces.append(bm.faces.new((rows[rings - 1][i], rows[rings - 1][(i + 1) % segs], top)))
    bm.faces.ensure_lookup_table()
    face_hex = {}
    for f in bm.faces:
        c = f.calc_center_median()
        bx, bz = c.x / rx, -c.y / rz
        face_hex[f] = SAND_WET if c.z < 0.14 else SAND     # wet ring shows just above the water
    return bm, face_hex


def grass_patch(bm, face_hex, body, centre, radius, seed, segs=28, rings=3):
    """An organic grass patch laid 3 cm over the sand: wobbly outline, two greens (a darker rim)."""
    cx, cy = centre
    outline = []
    for i in range(segs):
        a = i / segs * math.tau
        r = radius * (0.78 + 0.45 * n01(math.cos(a) * 1.3 + seed, math.sin(a) * 1.3, seed + 5))
        outline.append((math.cos(a) * r, math.sin(a) * r))
    centre_v = bm.verts.new((cx, cy, surface_z(body, cx, cy) + 0.03))
    rows = []
    for k in range(1, rings + 1):
        t = k / rings
        row = []
        for ox, oy in outline:
            x, y = cx + ox * t, cy + oy * t
            row.append(bm.verts.new((x, y, surface_z(body, x, y) + 0.03)))
        rows.append(row)
    for i in range(segs):
        f = bm.faces.new((centre_v, rows[0][i], rows[0][(i + 1) % segs]))
        face_hex[f] = GRASS
    for k in range(rings - 1):
        for i in range(segs):
            i2 = (i + 1) % segs
            f = bm.faces.new((rows[k][i], rows[k + 1][i], rows[k + 1][i2], rows[k][i2]))
            face_hex[f] = GRASS_DARK if k == rings - 2 else GRASS
    return outline


# Grass patches per island: browser (x, z) centre and radius; set around the palms, the props stay on sand
GRASS_PATCHES = {0: [(-2.4, -3.6, 2.6), (2.8, 4.4, 2.3)],
                 1: [(1.6, -4.2, 2.5), (-2.8, -1.8, 2.0)],
                 2: [(0, 0, 1.25)]}


def rock(name, seed, size, parent, loc, squash=0.7, rot=0.0):
    """The browser's rock (noisy icosphere squashed to 0.7 high), faceted, two-tone: lighter tops."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        n = 0.8 + n01(v.co.x * 2 + 5 + seed, -v.co.y * 2 + v.co.z, seed) * 0.4
        v.co = Vector((v.co.x * n, v.co.y * n, v.co.z * n * squash))
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((*size, 1)), verts=bm.verts)
    bm.faces.ensure_lookup_table()
    face_hex = {f: (ROCK_TOP if f.normal.z > 0.55 else ROCK) for f in bm.faces}
    return finish(name, bm, face_hex, parent, loc, outline=0.025, smooth_deg=0)


def tuft(bm, face_hex, at, seed, h=0.55):
    """A grass tuft: five thin blades leaning out from a point."""
    for k in range(5):
        a = k / 5 * math.tau + seed
        lean = 0.35 + 0.25 * n01(seed, k)
        hh = h * (0.7 + 0.5 * n01(k, seed))
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0)) * 0.06
        base = Vector(at) + d * 0.05
        tip = base + d * lean * hh + Vector((0, 0, hh))
        vs = [bm.verts.new(base - side), bm.verts.new(base + side), bm.verts.new(tip)]
        f = bm.faces.new(vs)
        face_hex[f] = GRASS if k % 2 else GRASS_DARK


def starfish(bm, face_hex, at, r, rot, hexc=STAR):
    """Flat five-point star lying on the sand (a tiny raised pyramid so it reads in toon light)."""
    c = bm.verts.new(Vector(at) + Vector((0, 0, 0.05)))
    ring = []
    for k in range(10):
        a = rot + k / 10 * math.tau
        rr = r if k % 2 == 0 else r * 0.42
        ring.append(bm.verts.new(Vector(at) + Vector((math.cos(a) * rr, math.sin(a) * rr, 0.01))))
    for k in range(10):
        f = bm.faces.new((ring[k], ring[(k + 1) % 10], c))
        face_hex[f] = hexc


def shell(bm, face_hex, at, r, rot):
    """Scallop shell: a low fan of ribs."""
    c = bm.verts.new(Vector(at) + Vector((0, 0, 0.0)))
    pts = []
    for k in range(7):
        a = rot - 0.9 + k / 6 * 1.8
        rr = r * (1.0 if k % 2 == 0 else 0.92)
        pts.append(bm.verts.new(Vector(at) + Vector((math.cos(a) * rr, math.sin(a) * rr, 0.06 * (1 - abs(k - 3) / 3) + 0.02))))
    for k in range(6):
        f = bm.faces.new((pts[k], pts[k + 1], c))
        face_hex[f] = SHELL


def surface_z(body, x, y):
    """Height of the island body at Blender (x, y): ray down onto the mesh."""
    from mathutils.bvhtree import BVHTree
    deps = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(body, deps)
    hit = tree.ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)))
    return hit[0].z if hit[0] else isH_body_fallback(x, y)


def isH_body_fallback(x, y):
    return 0.0


# What stands on each island in the browser (palms, umbrella, towel, ball, net) gets clear sand: no
# tufts or starfish there. Browser (x, z) pairs.
KEEP_CLEAR = {0: [(-2, -3), (2.5, 3.5), (1.4, -1), (2.4, 0.6), (-1.8, 2.2)],
              1: [(2, -4), (-2.6, -2), (-2.7, 2.5), (2.7, 2.5), (0, 2.5)],
              2: [(0, 0)]}
# Rocks from the browser (browser x, y, z, scale xyz)
ROCKS = {1: [(5.6, -0.4, 4, (1.3, 1.1, 1.0)), (-5.3, -0.5, -5, (1.0, 0.9, 1.2))],
         2: [(math.cos(i * 1.7) * 2.3, -0.4, math.sin(i * 1.7) * 2.8, (0.7 + i * 0.15,) * 3) for i in range(4)]}


def build_island(j):
    d = ISL[j]
    seed = j * 7.3
    name = f'Island{j + 1}'
    bm, face_hex = island_body(d, seed)
    body = finish(name, bm, face_hex, outline=0.05)
    body['browser_x'], body['phase'], body['rx'], body['rz'] = d['x'], d['ph'], d['rx'], d['rz']
    # decorations: grass tufts on the green, starfish and shells on the dry sand near the wet band
    dbm = bmesh.new()
    dhex = {}
    clear = KEEP_CLEAR.get(j, [])
    for gx, gz, gr in GRASS_PATCHES.get(j, []):
        grass_patch(dbm, dhex, body, (gx, -gz), gr, seed + gx)
    import random
    rnd = random.Random(j * 101 + 7)
    tufts = stars = shells = 0
    tries = 0
    while tries < 600 and (tufts < (14 if j < 2 else 5) or stars < (3 if j < 2 else 1) or shells < (4 if j < 2 else 2)):
        tries += 1
        bx = rnd.uniform(-d['rx'], d['rx']) * 0.92
        bz = rnd.uniform(-d['rz'], d['rz']) * 0.92
        if (bx / d['rx']) ** 2 + (bz / d['rz']) ** 2 > 0.85:
            continue
        if any((bx - cx) ** 2 + (bz - cz) ** 2 < 1.4 ** 2 for cx, cz in clear):
            continue
        z = surface_z(body, bx, -bz)
        on_grass = any((bx - gx) ** 2 + (bz - gz) ** 2 < (gr * 0.85) ** 2 for gx, gz, gr in GRASS_PATCHES.get(j, []))
        if on_grass and tufts < (14 if j < 2 else 5):
            tuft(dbm, dhex, (bx, -bz, z - 0.03), rnd.uniform(0, 6), h=rnd.uniform(0.4, 0.7))
            tufts += 1
        elif not on_grass and 0.2 < z < 0.6:
            if stars < (3 if j < 2 else 1) and rnd.random() < 0.5:
                starfish(dbm, dhex, (bx, -bz, z), rnd.uniform(0.22, 0.3), rnd.uniform(0, 6),
                         STAR if stars % 2 == 0 else '#FFB13D')
                stars += 1
            elif shells < (4 if j < 2 else 2):
                shell(dbm, dhex, (bx, -bz, z), rnd.uniform(0.16, 0.22), rnd.uniform(0, 6))
                shells += 1
    deco = finish(name + '_Deco', dbm, dhex, parent=body, outline=0.012, smooth_deg=0)
    for k, (x, y, z, s) in enumerate(ROCKS.get(j, [])):
        rock(f'{name}_Rock{k + 1}', j * 13 + k, s, body, (x, -z, y), rot=k * 1.3)
    return body


LAYOUT = (-19.0, 0.0, 14.0)   # preview only: Scenery.cs places them in the game


def build_islands():
    vcol_mat()
    out = {}
    for j in range(len(ISL)):
        b = build_island(j)
        # lay them out side by side the way the browser's x spreads them (centred on x = 24)
        b.location = (LAYOUT[j], 0, 0)
        tri = sum(len(p.vertices) - 2 for o in [b] + list(b.children) for p in o.data.polygons)
        out[b.name] = tri
    return out


# ---------------------------------------------------------------- preview render
def render(path, size=(1100, 800), shots=None, water=True):
    """Toon preview of the Scenery collection over a flat water plane, several camera shots side by side."""
    import numpy as np
    sc = bpy.context.scene
    keep = set(scenery_col().all_objects)
    for o in bpy.data.objects:
        o.hide_render = o not in keep
    tmp_objs = []
    if water:
        wm = bpy.data.materials.get('PREVIEW_Water') or bpy.data.materials.new('PREVIEW_Water')
        wm.use_nodes = True
        wm.node_tree.nodes.clear()
        em = wm.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = srgb(WATER)
        wm.node_tree.links.new(em.outputs[0], wm.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.05))   # water ~ level with the island origin (IslandY -1.5, floats -1.6)
        wp = bpy.context.active_object
        wp.name = 'PrevWater'
        wp.data.materials.append(wm)
        tmp_objs.append(wp)
    cam = bpy.data.objects.new('PrevCam', bpy.data.cameras.new('PrevCam'))
    sun = bpy.data.objects.new('PrevSun', bpy.data.lights.new('PrevSun', 'SUN'))
    for o in (cam, sun):
        sc.collection.objects.link(o)
        tmp_objs.append(o)
    sun.data.energy, sun.data.angle, sun.data.use_shadow = 4, 0.0, False
    sun.rotation_euler = (math.radians(50), 0, math.radians(150))
    sc.camera = cam
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.get('Scenery_World') or bpy.data.worlds.new('Scenery_World')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = srgb('#9FD8EF')
    w.node_tree.links.new(bg.outputs[0], w.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
    sc.world = w
    shots = shots or [((0, -38, 34), (0, 2, 0), 35), ((-31, -17, 7), (-17, 0, 0.6), 40)]
    tiles = []
    tmp = os.path.join(os.path.dirname(path), '_tile.png')
    try:
        for pos, at, lens in shots:
            cam.location = pos
            cam.data.lens = lens
            cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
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
    finally:
        for o in tmp_objs:
            me = o.data if o.type == 'MESH' else None
            bpy.data.objects.remove(o)
            if me:
                bpy.data.meshes.remove(me)
        for o in bpy.data.objects:
            o.hide_render = False
    return path


# ================================================================ step b: palms
# index.html mkPalm: trunk tube through (0,-.5,0) (.25,2,0) (.8,4,0) (1.7,5.6,0), radius .4 -> .2;
# crown at the trunk top with 9 fronds (rotation (0, i*TAU/9 + (i%2)*.2, .3 - (i%3)*.28), order YZX) and
# 3 coconuts (r .24) at (cos(i*2.1)*.3, -.25, sin(i*2.1)*.3). Frond: length 4.2, arcs up .8t then droops
# 1.9t^2, width 1.1*sin(pi*min(1, 1.05t + .08)) + .05, edges droop .35 * width.
# Built in browser coordinates, then turned into Blender's: (x, y, z) -> (x, -z, y).
TRUNK = '#C98A4B'
TRUNK_RING = '#A8693A'
LEAF = '#4FD13A'
LEAF_UNDER = '#2E9E3A'
LEAF_RIB = '#9BE86A'
COCONUT = '#8A5A2E'
B2B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # browser -> Blender
TRUNK_PTS = [Vector(p) for p in ((0, -0.5, 0), (0.25, 2, 0), (0.8, 4, 0), (1.7, 5.6, 0))]
CROWN = TRUNK_PTS[-1]
# index.html islands: browser (x, z, sink, scale, ry) for every palm; sink is at(x, z, .3)
PALMS = {0: [(-2, -3, 0.9, 0.3), (2.5, 3.5, 0.75, 2.5)],
         1: [(2, -4, 0.95, 4), (-2.6, -2, 0.7, 1.2)],
         2: [(0, 0, 0.55, 1)]}


def _catmull_path(pts, t):
    """Point on the Catmull-Rom curve through pts (three.js CatmullRomCurve3, centripetal-ish enough)."""
    n = len(pts) - 1
    f = min(t * n, n - 1e-6)
    i = int(f)
    u = f - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def palm_trunk(bands=14, sides=9):
    """Banded tube: every band swells a little at its top ring, alternating two warm browns."""
    bm = bmesh.new()
    face_hex = {}
    steps = bands * 2
    rings = []
    prev_t = None
    for k in range(steps + 1):
        t = k / steps
        p = _catmull_path(TRUNK_PTS, t)
        tan = (_catmull_path(TRUNK_PTS, min(1, t + 1e-3)) - _catmull_path(TRUNK_PTS, max(0, t - 1e-3))).normalized()
        side = tan.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(tan).normalized()
        r = (0.4 - 0.2 * t) * (1.12 if k % 2 == 0 and 0 < k < steps else 1.0)
        ring = [bm.verts.new(B2B @ (p + (side * math.cos(a) + up * math.sin(a)) * r))
                for a in (i / sides * math.tau for i in range(sides))]
        rings.append(ring)
    for k in range(steps):
        for i in range(sides):
            i2 = (i + 1) % sides
            f = bm.faces.new((rings[k][i], rings[k][i2], rings[k + 1][i2], rings[k + 1][i]))
            face_hex[f] = TRUNK if (k // 2) % 2 == 0 else TRUNK_RING
    cap = bm.verts.new(B2B @ CROWN + Vector((0, 0, 0.05)))
    for i in range(sides):
        f = bm.faces.new((rings[-1][i], rings[-1][(i + 1) % sides], cap))
        face_hex[f] = LEAF_UNDER
    return bm, face_hex


def frond_bm(steps=14):
    """One frond in the browser's frond space (+x out, +y up), at the crown origin: a rib with sawtooth
    leaflets on both sides; the underside is a darker flipped copy so it reads from below."""
    bm = bmesh.new()
    face_hex = {}

    def P(t, u):
        w = 1.1 * math.sin(math.pi * min(1.0, t * 1.05 + 0.08)) + 0.05
        return Vector((t * 4.2, 0.8 * t - 1.9 * t * t - abs(u) * w * 0.35, u * w))

    spine = [bm.verts.new(P(k / steps, 0)) for k in range(steps + 1)]
    for k in range(steps):
        t0, t1 = k / steps, (k + 1) / steps
        tm = min(1.0, t1 + 0.6 / steps)
        for u in (-0.5, 0.5):
            tip = bm.verts.new(P(tm, u))
            # leaflet: from the spine segment out to a tip swept toward the frond's end
            vs = (spine[k], spine[k + 1], tip) if u > 0 else (spine[k + 1], spine[k], tip)
            f = bm.faces.new(vs)
            face_hex[f] = LEAF
    # rib: a thin raised strip along the spine
    for k in range(steps):
        a, b = spine[k].co, spine[k + 1].co
        lift = Vector((0, 0.03, 0))
        side = Vector((0, 0, 0.05 * (1 - k / steps) + 0.015))
        vs = [bm.verts.new(a - side + lift), bm.verts.new(b - side * 0.9 + lift), bm.verts.new(b + side * 0.9 + lift), bm.verts.new(a + side + lift)]
        f = bm.faces.new(vs)
        face_hex[f] = LEAF_RIB
    # underside
    tops = list(bm.faces)
    for f in tops:
        if face_hex[f] == LEAF_RIB:
            continue
        vs = [bm.verts.new(v.co - Vector((0, 0.012, 0))) for v in reversed(f.verts)]
        g = bm.faces.new(vs)
        face_hex[g] = LEAF_UNDER
    return bm, face_hex


def build_palm(name='Palm'):
    """Template palm at the origin, in Blender axes: Palm (trunk, origin at the browser root) > Crown
    (coconuts, origin at the trunk top) > Frond1-9 (origin at the crown, ready to sway)."""
    col = bpy.data.collections.get('PalmTemplate')
    if col is None:
        col = bpy.data.collections.new('PalmTemplate')
        scenery_col().children.link(col)
    bm, hexes = palm_trunk()
    trunk = finish(name, bm, hexes, outline=0.03, smooth_deg=50)
    crown_at = B2B @ CROWN
    cbm = bmesh.new()
    chex = {}
    for i in range(3):
        s = bmesh.new()
        bmesh.ops.create_uvsphere(s, u_segments=8, v_segments=6, radius=0.24)
        bmesh.ops.translate(s, verts=s.verts, vec=B2B @ Vector((math.cos(i * 2.1) * 0.3, -0.25, math.sin(i * 2.1) * 0.3)))
        me = bpy.data.meshes.new('tmp')
        s.to_mesh(me)
        s.free()
        n0 = len(cbm.faces)
        cbm.from_mesh(me)
        bpy.data.meshes.remove(me)
        cbm.faces.ensure_lookup_table()
        for f in cbm.faces[n0:]:
            chex[f] = COCONUT
    crown = finish(name + '_Crown', cbm, chex, parent=trunk, loc=crown_at, outline=0.02)
    for i in range(9):
        fbm, fhex = frond_bm()
        ry = i * math.tau / 9 + (i % 2) * 0.2
        rz = 0.3 - (i % 3) * 0.28
        R = B2B @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rz, 4, 'Z')
        bmesh.ops.transform(fbm, matrix=R, verts=fbm.verts)
        finish(f'{name}_Frond{i + 1}', fbm, fhex, parent=crown, outline=0.012, smooth_deg=40)
    for o in [trunk] + list(trunk.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    tri = sum(len(p.vertices) - 2 for o in [trunk] + list(trunk.children_recursive) for p in o.data.polygons)
    return trunk, tri


def place_palms(template_offset=(0, 300, 0)):
    """Collection instances of the template palm on the preview islands, where index.html plants them."""
    col = bpy.data.collections['PalmTemplate']
    bpy.data.objects['Palm'].location = template_offset
    col.instance_offset = template_offset
    for o in [o for o in scenery_col().objects if o.name.startswith('PalmAt')]:
        bpy.data.objects.remove(o)
    n = 0
    for j, palms in PALMS.items():
        d = ISL[j]
        for (x, z, s, ry) in palms:
            e = bpy.data.objects.new(f'PalmAt{j + 1}_{n}', None)
            e.instance_type, e.instance_collection = 'COLLECTION', col
            scenery_col().objects.link(e)
            e.location = (LAYOUT[j] + x, -z, isH(d, x, z) - 0.3)
            e.rotation_euler = (0, 0, ry)
            e.scale = (s, s, s)
            n += 1
    return n


# ================================================================ step c: props and floats
# index.html island props (browser units):
#   island 1: umbrella at (1.4, at(1.4,-1), -1) tilted .15 about z: chrome pole r .05 h 3.2, canopy lathe
#             [[0,3.15],[.7,3.05],[1.4,2.8],[2,2.45],[2.1,2.35]] in 8 pink/white stripes;
#             towel 1.4 x 2.6 at (2.4, at(2.4,.6,-.08), .6) turned .4, 6 yellow/blue stripes;
#             beach ball r .5 at (-1.8, at(-1.8,2.2,-.45), 2.2): gores pink, white, blue, white, yellow, white
#   island 2: volleyball net at (0, at(0,2.5), 2.5): chrome poles r .07 h 2.8 at x +-2.7, net 5.4 x 1
#             centred 2.1 high, white top band 5.4 x .1 x .04 at 2.62
# floats (mkFloat): buoy = red lathe [[0,-.6],[.7,-.5],[.85,0],[.6,.6],[.25,1.6],[0,1.7]] with a white
#   band (torus .75/.1 at .35) and a lamp (r .16 at 1.78, blinks); swim ring = torus 1.1/.45, 12 stripes
#   of aqua, sunshine or pink with white.
CHROME = '#DFE6F0'
WHITE = '#FFFFFF'
HERO_PINK = '#FF3D8B'
TOWEL_A, TOWEL_B = '#FFE14D', '#52C8FF'
BALL = ['#FF3D8B', WHITE, '#40C8FF', WHITE, '#FFE14D', WHITE]
NET = '#2C2350'
BUOY = '#FF3D3D'
LAMP = '#FFEF80'
RING_COLS = {'Aqua': '#52F2FF', 'Sun': '#FFE14D', 'Pink': '#FF7AC8'}


def _lathe(bm, face_hex, profile, segs, hex_of, under=None):
    """Surface of revolution about Blender Z; profile = [(radius, height)]; hex_of(seg, band) colours a face.
    under: also add a flipped copy inside, in that colour (for thin shells like the canopy)."""
    rings = []
    for r, h in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, h))] * segs)
        else:
            rings.append([bm.verts.new((math.cos(i / segs * math.tau) * r, math.sin(i / segs * math.tau) * r, h)) for i in range(segs)])
    made = []
    for j in range(len(profile) - 1):
        for i in range(segs):
            i2 = (i + 1) % segs
            vs = [rings[j][i], rings[j][i2], rings[j + 1][i2], rings[j + 1][i]]
            uniq = []
            for v in vs:
                if v not in uniq:
                    uniq.append(v)
            f = bm.faces.new(uniq)
            face_hex[f] = hex_of(i, j)
            made.append(f)
    if under:
        for f in made:
            g = bm.faces.new([bm.verts.new(v.co - Vector((0, 0, 0.03))) for v in reversed(f.verts)])   # under the shell
            face_hex[g] = under
    return made


def _torus(bm, face_hex, R, r, nu, nv, hex_of, centre=(0, 0, 0)):
    c = Vector(centre)
    grid = [[bm.verts.new(c + Vector((math.cos(a) * (R + r * math.cos(b)), math.sin(a) * (R + r * math.cos(b)), r * math.sin(b))))
             for b in (j / nv * math.tau for j in range(nv))] for a in (i / nu * math.tau for i in range(nu))]
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((grid[i][j], grid[(i + 1) % nu][j], grid[(i + 1) % nu][(j + 1) % nv], grid[i][(j + 1) % nv]))
            face_hex[f] = hex_of(i, j)


def _cyl(bm, face_hex, p0, p1, r, hexc, sides=8):
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    s = ax.orthogonal().normalized()
    t = ax.cross(s)
    ring = lambda p: [bm.verts.new(p + (s * math.cos(a) + t * math.sin(a)) * r) for a in (i / sides * math.tau for i in range(sides))]
    a, b = ring(p0), ring(p1)
    for i in range(sides):
        f = bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
        face_hex[f] = hexc
    for cap, rev in ((a, True), (b, False)):
        f = bm.faces.new(list(reversed(cap)) if rev else cap)
        face_hex[f] = hexc


def _box(bm, face_hex, centre, size, hexc):
    g = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(centre) @ Matrix.Diagonal((*size, 1)), verts=g['verts'])
    for f in {f for v in g['verts'] for f in v.link_faces}:
        face_hex[f] = hexc


def prop_umbrella(name='Umbrella'):
    """Origin at the pole's foot; the browser's .15 tilt is left to the placement."""
    bm, fh = bmesh.new(), {}
    _cyl(bm, fh, (0, 0, -0.1), (0, 0, 3.25), 0.05, CHROME, sides=6)
    prof = [(0, 3.15), (0.7, 3.05), (1.4, 2.8), (2.0, 2.45), (2.1, 2.35)]
    _lathe(bm, fh, prof, 16, lambda i, j: HERO_PINK if i % 2 == 0 else WHITE, under='#E9DDE8')
    bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=0.08)   # finial
    fin = [v for v in bm.verts if v.co.length < 0.09]
    bmesh.ops.translate(bm, verts=fin, vec=(0, 0, 3.22))
    for f in {f for v in fin for f in v.link_faces}:
        fh[f] = HERO_PINK
    return finish(name, bm, fh, outline=0.02, smooth_deg=30)


def prop_towel(name='Towel'):
    """1.4 x 2.6, six bands along its length, a rolled-up end for shape."""
    bm, fh = bmesh.new(), {}
    for k in range(6):
        y0 = -1.3 + k * 2.6 / 6
        _box(bm, fh, (0, y0 + 1.3 / 6, 0.01), (1.4, 2.6 / 6, 0.02), TOWEL_A if k % 2 == 0 else TOWEL_B)
    _cyl(bm, fh, (-0.7, 1.32, 0.11), (0.7, 1.32, 0.11), 0.11, TOWEL_B, sides=8)
    return finish(name, bm, fh, outline=0.012, smooth_deg=0)


def prop_ball(name='BeachBall', r=0.5):
    bm, fh = bmesh.new(), {}
    prof = [(math.sin(a) * r, -math.cos(a) * r) for a in (k / 8 * math.pi for k in range(9))]
    _lathe(bm, fh, prof, 12, lambda i, j: WHITE if j in (0, 7) else BALL[i // 2])
    for v in bm.verts:
        v.co.z += r
    return finish(name, bm, fh, outline=0.015, smooth_deg=60)


def prop_net(name='VolleyballNet'):
    """Poles, a mesh of thin cords (double-sided) and the white top band; origin on the ground, centred."""
    bm, fh = bmesh.new(), {}
    for k in (-1, 1):
        _cyl(bm, fh, (k * 2.7, 0, -0.1), (k * 2.7, 0, 2.8), 0.07, CHROME, sides=8)
    w, h, z0 = 5.4, 1.0, 1.6
    cord = 0.025
    for i in range(19):                       # vertical cords
        x = -w / 2 + i * w / 18
        for sgn in (1, -1):
            vs = [bm.verts.new((x - cord, 0, z0)), bm.verts.new((x + cord, 0, z0)), bm.verts.new((x + cord, 0, z0 + h)), bm.verts.new((x - cord, 0, z0 + h))]
            f = bm.faces.new(vs if sgn > 0 else list(reversed(vs)))
            fh[f] = NET
    for j in range(5):                        # horizontal cords
        z = z0 + j * h / 4
        for sgn in (1, -1):
            vs = [bm.verts.new((-w / 2, -0.003 * sgn, z - cord)), bm.verts.new((w / 2, -0.003 * sgn, z - cord)), bm.verts.new((w / 2, -0.003 * sgn, z + cord)), bm.verts.new((-w / 2, -0.003 * sgn, z + cord))]
            f = bm.faces.new(vs if sgn > 0 else list(reversed(vs)))
            fh[f] = NET
    _box(bm, fh, (0, 0, 2.62), (5.4, 0.04, 0.1), WHITE)
    return finish(name, bm, fh, outline=0.0, smooth_deg=0)


def prop_buoy(name='Buoy'):
    """Red buoy, white band, and its lamp as its own child object (Scenery.cs blinks it)."""
    bm, fh = bmesh.new(), {}
    prof = [(0, -0.6), (0.7, -0.5), (0.85, 0), (0.6, 0.6), (0.25, 1.6), (0, 1.7)]
    _lathe(bm, fh, prof, 16, lambda i, j: BUOY)
    _torus(bm, fh, 0.75, 0.1, 16, 6, lambda i, j: WHITE, centre=(0, 0, 0.35))
    _cyl(bm, fh, (0, 0, 1.6), (0, 0, 1.7), 0.12, CHROME, sides=8)
    body = finish(name, bm, fh, outline=0.03, smooth_deg=40)
    lb, lh = bmesh.new(), {}
    bmesh.ops.create_uvsphere(lb, u_segments=8, v_segments=6, radius=0.16)
    for f in lb.faces:
        lh[f] = LAMP
    finish(name + '_Lamp', lb, lh, parent=body, loc=(0, 0, 1.78), outline=0.0)
    return body


def prop_swim_ring(kind='Aqua'):
    bm, fh = bmesh.new(), {}
    c = RING_COLS[kind]
    _torus(bm, fh, 1.1, 0.45, 24, 10, lambda i, j: c if (i // 2) % 2 == 0 else WHITE)
    return finish('SwimRing_' + kind, bm, fh, outline=0.03, smooth_deg=50)


def build_props():
    """Every prop at the origin in the 'Props' collection, and placed copies on the preview islands."""
    col = bpy.data.collections.get('Props') or bpy.data.collections.new('Props')
    if col.name not in scenery_col().children:
        scenery_col().children.link(col)
    made = [prop_umbrella(), prop_towel(), prop_ball(), prop_net(), prop_buoy()] + [prop_swim_ring(k) for k in RING_COLS]
    stats = {}
    for o in made:
        for x in [o] + list(o.children_recursive):
            for c in list(x.users_collection):
                c.objects.unlink(x)
            col.objects.link(x)
        stats[o.name] = sum(len(p.vertices) - 2 for x in [o] + list(o.children_recursive) for p in x.data.polygons)
    # templates out of the way; placed copies share their meshes
    for o in made:
        o.location = (0, 300, 0)
    for o in [o for o in scenery_col().objects if o.name.startswith('Placed_')]:
        bpy.data.objects.remove(o)

    def place(src, x, y, z, rz=0.0, ry=0.0):
        o = bpy.data.objects.new('Placed_' + src.name, src.data)
        scenery_col().objects.link(o)
        o.location, o.rotation_euler = (x, y, z), (0, ry, rz)
        for m in src.modifiers:
            md = o.modifiers.new(m.name, m.type)
            md.thickness, md.offset, md.use_flip_normals, md.material_offset = m.thickness, m.offset, m.use_flip_normals, m.material_offset
        for ch in src.children:
            c = bpy.data.objects.new('Placed_' + ch.name, ch.data)
            scenery_col().objects.link(c)
            c.parent, c.location = o, ch.location
        return o

    O = {o.name: o for o in made}
    d0, d1 = ISL[0], ISL[1]
    at = lambda d, x, z, e=0.05: isH(d, x, z) - e
    L0, L1 = LAYOUT[0], LAYOUT[1]
    place(O['Umbrella'], L0 + 1.4, 1, at(d0, 1.4, -1), ry=-0.15)
    place(O['Towel'], L0 + 2.4, -0.6, at(d0, 2.4, 0.6, -0.08), rz=0.4)
    place(O['BeachBall'], L0 - 1.8, -2.2, at(d0, -1.8, 2.2, 0.08))   # origin at its foot
    place(O['VolleyballNet'], L1, -2.5, at(d1, 0, 2.5))
    # floats in the water between the islands (FloatY -1.6 vs IslandY -1.5: 0.1 under the island origin)
    for k, (x, y, src) in enumerate([(-8, -9, 'Buoy'), (8.5, 7, 'Buoy'), (-9, 8, 'SwimRing_Aqua'),
                                     (7, -10, 'SwimRing_Sun'), (20, 8, 'SwimRing_Pink'), (-26, 9, 'SwimRing_Sun')]):
        place(O[src], x, y, -0.1, rz=k * 1.0)
    return stats


# ================================================================ step d: export for Unity
OUT_DIR = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Scenery')
EXPORTS = ['Island1', 'Island2', 'Island3', 'Palm', 'Umbrella', 'Towel', 'BeachBall', 'VolleyballNet',
           'Buoy', 'SwimRing_Aqua', 'SwimRing_Sun', 'SwimRing_Pink']


def export_one(name):
    """FBX of one template (with its children) at the origin: preview outlines stripped, one vertex-colour
    material (Scenery_VertexColour -> Toon_VertexColour in Unity). Imported with bakeAxisConversion, Blender
    (x, y, z) lands in Unity as (x, z, y): the browser's coordinates mirrored in z, so the scene gives each
    instance a (1, 1, -1) scale under Scenery's mirrored roots."""
    src = bpy.data.objects[name]
    parts = [src] + list(src.children_recursive)
    copies = {}
    for o in parts:
        me = o.data.copy()
        while len(me.materials) > 1:
            me.materials.pop()
        c = bpy.data.objects.new(o.name + '_x', me)
        bpy.context.scene.collection.objects.link(c)
        copies[o] = c
    for o, c in copies.items():
        if o.parent in copies:
            c.parent = copies[o.parent]
            c.matrix_parent_inverse = Matrix()
            c.location, c.rotation_euler, c.scale = o.location, o.rotation_euler, o.scale
    root = copies[src]
    root.location, root.rotation_euler, root.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    saved = {o: o.name for o in parts}
    for o in parts:
        o.name = o.name + '_src'
    for o, c in copies.items():
        c.name = saved[o]
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for c in copies.values():
            c.select_set(True)
        bpy.context.view_layer.objects.active = root
        path = os.path.join(OUT_DIR, name + '.fbx')
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={'MESH'},
            apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
            axis_forward='-Z', axis_up='Y', bake_space_transform=False,   # baking breaks nested parts
            use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=False,    # (the fronds); Unity's
            colors_type='LINEAR', add_leaf_bones=False, bake_anim=False, path_mode='STRIP')   # bakeAxisConversion does it
        tris = sum(len(p.vertices) - 2 for c in copies.values() for p in c.data.polygons)
    finally:
        for c in copies.values():
            me = c.data
            bpy.data.objects.remove(c)
            bpy.data.meshes.remove(me)
        for o, n in saved.items():
            o.name = n
    return tris


def export_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    return {n: export_one(n) for n in EXPORTS}
