# Builds the three power-up pickups (P coin, gem, bomb item) in the open Blender scene.
# Run inside Blender (Text Editor or the MCP add-on): exec(open(r"...\build_pickups.py").read())
# Rules: art/ART_BIBLE.md prop budget (<= 800 tris, <= 2 materials), 1 unit = 1 m, origin at centre.
# The front face of the P coin points -Y in Blender (+Z in Unity). Gem and bomb spin around Z (Unity Y).
# Objects get a PREVIEW_Outline solidify + material slot for toon renders; export_pickups.py strips them.
import bpy, bmesh, math
from mathutils import Matrix, Vector

ROT = Matrix.Rotation(math.radians(90), 4, 'X')  # +Z -> -Y


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (lin(c[0]), lin(c[1]), lin(c[2]), 1.0)


SHADOW = srgb('#6B7A9E')


def toon_mat(name, hexc, edge=0.3):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    base = srgb(hexc)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].position = 0.0
    e[0].color = tuple(base[i] * (0.45 + 0.55 * SHADOW[i]) for i in range(3)) + (1,)
    e[1].position = edge
    e[1].color = base
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = base
    return m


def outline_mat():
    m = bpy.data.materials.get('PREVIEW_Outline') or bpy.data.materials.new('PREVIEW_Outline')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = srgb('#1B1036')
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True   # the inverted hull must not shadow the model inside it
    return m


def lathe(bm, profile, segs, twist=None, mat_of=None):
    """Revolve (r, z) points around Z. r == 0 makes a pole. mat_of(ring_index, seg_index) -> slot."""
    rings = []
    for i, (r, z) in enumerate(profile):
        off = twist[i] if twist else 0.0
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * (k + off) / segs),
                                        r * math.sin(2 * math.pi * (k + off) / segs), z)) for k in range(segs)])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(segs):
            k2 = (k + 1) % segs
            if len(a) == 1:
                vs = [a[0], b[k], b[k2]]
            elif len(b) == 1:
                vs = [a[k], a[k2], b[0]]
            else:
                vs = [a[k], a[k2], b[k2], b[k]]
            f = bm.faces.new(vs)
            if mat_of:
                f.material_index = mat_of(i, k)


def _arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def _rounded_corner(x, y, r, a0, n=3):
    # corner whose arc centre is (x, y); a0 = start angle in degrees, sweeps +90
    return _arc(x, y, r, a0, a0 + 90, n)


def _glyph(ch):
    """Chunky rounded P / B drawn as 2D outlines (height 1, centred). Returns (outer, [holes]), CCW outer."""
    rc = 0.14
    L, S = -0.38, -0.02          # stem left / right edge
    if ch == 'P':
        outer = []
        outer += _rounded_corner(L + rc, -0.5 + rc, rc, 180)          # bottom-left
        outer += _rounded_corner(S - rc, -0.5 + rc, rc, 270)          # bottom-right of stem
        outer += [(S, -0.10)]
        outer += _arc(0.08, 0.20, 0.30, -90, 90, 7)                   # bowl
        outer += _rounded_corner(L + rc, 0.5 - rc, rc, 90)            # top-left
        holes = [[(S + 0.02, 0.09)] + _arc(0.08, 0.20, 0.11, -90, 90, 5) + [(S + 0.02, 0.31)]]
    else:  # 'B'
        outer = []
        outer += _rounded_corner(L + rc, -0.5 + rc, rc, 180)
        outer += [(0.06, -0.5)]
        outer += _arc(0.06, -0.23, 0.27, -90, 90, 7)                  # lower bowl
        outer += [(0.0, 0.05)]                                        # waist
        outer += _arc(0.06, 0.28, 0.22, -90, 90, 6)                   # upper bowl
        outer += _rounded_corner(L + rc, 0.5 - rc, rc, 90)
        holes = [[(S + 0.02, -0.345)] + _arc(0.06, -0.23, 0.115, -90, 90, 5) + [(S + 0.02, -0.115)],
                 [(S + 0.02, 0.19)] + _arc(0.06, 0.28, 0.09, -90, 90, 4) + [(S + 0.02, 0.37)]]
    return outer, holes


def letter(ch, height, depth):
    """Raised letter: flat front cap facing +Z at z=+depth, sides down to z=-depth (no back cap; it sits
    embedded in the surface behind it). Our own rounded glyphs, no font needed."""
    outer, holes = _glyph(ch)
    bm = bmesh.new()
    loops = []
    for pts in [outer] + holes:
        # drop near-duplicate points
        clean = []
        for p in pts:
            if not clean or (Vector(p) - Vector(clean[-1])).length > 1e-4:
                clean.append(p)
        if (Vector(clean[0]) - Vector(clean[-1])).length < 1e-4:
            clean.pop()
        loops.append([bm.verts.new((x, y, depth)) for (x, y) in clean])
    edges = []
    for lp in loops:
        for i in range(len(lp)):
            edges.append(bm.edges.new((lp[i], lp[(i + 1) % len(lp)])))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    for lp in loops:
        low = [bm.verts.new((v.co.x, v.co.y, -depth)) for v in lp]
        for i in range(len(lp)):
            j = (i + 1) % len(lp)
            bm.faces.new((lp[j], lp[i], low[i], low[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    xs = [v.co.x for v in bm.verts]
    c = Vector(((min(xs) + max(xs)) / 2, 0, 0))
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((height, height, 1, 1)) @ Matrix.Translation(-c), verts=bm.verts)
    return bm


def merge(dst, src, matrix, slot, flat=True):
    bmesh.ops.transform(src, matrix=matrix, verts=src.verts)
    for f in src.faces:
        f.material_index = slot
        f.smooth = not flat
    me = bpy.data.meshes.new('tmp')
    src.to_mesh(me)
    src.free()
    dst.from_mesh(me)
    bpy.data.meshes.remove(me)


def finish(name, bm, mats, loc, smooth=True, crease_deg=28):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth and f.smooth
    for e in bm.edges:
        lf = e.link_faces
        e.smooth = (len(lf) == 2 and lf[0].material_index == lf[1].material_index
                    and lf[0].normal.angle(lf[1].normal, 0) < math.radians(crease_deg))
    old = bpy.data.objects.get(name)
    if old:
        om = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(om)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats + [outline_mat()]:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    md = ob.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
    md.thickness, md.offset, md.use_flip_normals, md.material_offset = 0.045, 1, True, 10
    return ob


def smooth_all(bm):
    for f in bm.faces:
        f.smooth = True


def build():
    pink = toon_mat('Pickup_HotPink', '#FF3D8B')
    white = toon_mat('Pickup_White', '#FFFFFF')
    sun = toon_mat('Pickup_Sunshine', '#FFE14D')
    sun_lt = toon_mat('Pickup_SunshineLight', '#FFF6B8')

    # ---- P coin: pink face, white rim, raised white P on both faces, 1.9 m across
    bm = bmesh.new()
    prof = [(0, 0.12), (0.64, 0.12), (0.70, 0.19), (0.87, 0.21), (0.95, 0.12),
            (0.95, -0.12), (0.87, -0.21), (0.70, -0.19), (0.64, -0.12), (0, -0.12)]
    lathe(bm, prof, 24, mat_of=lambda i, k: 1 if 1 <= i <= 7 else 0)
    smooth_all(bm)
    bmesh.ops.transform(bm, matrix=ROT, verts=bm.verts)
    merge(bm, letter('P', 1.0, 0.07), Matrix.Translation((0.02, -0.17, 0)) @ ROT, 1)
    merge(bm, letter('P', 1.0, 0.07), Matrix.Translation((-0.02, 0.17, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ ROT, 1)
    coin = finish('Pickup_Power', bm, [pink, white], (-2.4, 0, 0))

    # ---- Gem: tall 8-sided brilliant, ~0.9 m wide x 1.25 m tall (pointy so it never reads as a round bullet); light table + alternating light pavilion facets so it sparkles as it spins
    bm = bmesh.new()
    gprof = [(0, 0.46), (0.24, 0.46), (0.38, 0.33), (0.46, 0.14), (0.46, 0.07), (0.28, -0.30), (0, -0.78)]
    lathe(bm, gprof, 8, twist=[0, 0, 0.5, 0, 0, 0.5, 0],
          mat_of=lambda i, k: 1 if i == 0 or (i >= 4 and k % 2 == 0) or (i == 2 and k % 2 == 1) else 0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    gem = finish('Pickup_Gem', bm, [sun, sun_lt], (0, 0, 0.1), smooth=False)

    # ---- Bomb item: white ball ~1.8 m, raised pink band, pink B front and back, fuse with a white spark
    bm = bmesh.new()
    R, N = 0.88, 10
    prof = [(R * math.sin(math.pi * i / N), R * math.cos(math.pi * i / N)) for i in range(N + 1)]
    prof = [(r * 1.07 if -0.4 < z < 0.2 else r, z) for (r, z) in prof]
    mid = lambda i: (prof[i][1] + prof[i + 1][1]) / 2
    lathe(bm, prof, 16, mat_of=lambda i, k: 1 if -0.32 < mid(i) < 0.12 else 0)
    smooth_all(bm)
    cap = bmesh.new()
    lathe(cap, [(0, 1.02), (0.19, 1.02), (0.22, 0.94), (0.22, 0.78), (0, 0.78)], 8)
    merge(bm, cap, Matrix.Identity(4), 1, flat=False)
    fuse = bmesh.new()
    pts = [Vector((0, 0, 1.0)), Vector((0.05, 0, 1.18)), Vector((0.17, 0, 1.31)), Vector((0.32, 0, 1.36))]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, 3)] - pts[max(i - 1, 0)]).normalized()
        q = d.to_track_quat('Z', 'Y')
        rings.append([fuse.verts.new(p + q @ Vector((0.055 * math.cos(a * math.pi / 3), 0.055 * math.sin(a * math.pi / 3), 0)))
                      for a in range(6)])
    for i in range(3):
        for k in range(6):
            fuse.faces.new([rings[i][k], rings[i][(k + 1) % 6], rings[i + 1][(k + 1) % 6], rings[i + 1][k]])
    fuse.faces.new(rings[3])
    merge(bm, fuse, Matrix.Identity(4), 1, flat=False)
    star = bmesh.new()
    top, bot = [], []
    for k in range(8):
        a = k * math.pi / 4
        r = 0.30 if k % 2 == 0 else 0.10
        top.append(star.verts.new((r * math.cos(a), r * math.sin(a), 0.05)))
        bot.append(star.verts.new((r * math.cos(a), r * math.sin(a), -0.05)))
    star.faces.new(top)
    star.faces.new(list(reversed(bot)))
    for k in range(8):
        star.faces.new([top[k], bot[k], bot[(k + 1) % 8], top[(k + 1) % 8]])
    merge(bm, star, Matrix.Translation((0.40, 0, 1.40)) @ ROT @ Matrix.Rotation(math.radians(15), 4, 'Z'), 0)
    merge(bm, letter('B', 0.66, 0.12), Matrix.Translation((0, -0.74, 0.46)) @ Matrix.Rotation(math.radians(-28), 4, 'X') @ ROT, 1)
    merge(bm, letter('B', 0.66, 0.12), Matrix.Translation((0, 0.74, 0.46)) @ Matrix.Rotation(math.radians(28), 4, 'X')
          @ Matrix.Rotation(math.pi, 4, 'Z') @ ROT, 1)
    bomb = finish('Pickup_Bomb', bm, [white, pink], (2.4, 0, -0.15))

    tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    return {o.name: {"tris": tris(o), "size_m": [round(v, 2) for v in o.dimensions]} for o in (coin, gem, bomb)}
