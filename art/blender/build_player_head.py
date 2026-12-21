# Player head and hair on top of the approved v4 body blockout.
# Run inside Blender: ns = {'__file__': r"...\build_player_head.py"}; exec(open(ns['__file__']).read(), ns); ns['build']()
# Face features are a painted texture (art/textures/player_face.png) projected from the front, so expressions
# can later be texture swaps. Hair = a scalp cap + tapered strand clumps (bangs, side locks, high whip ponytail).
# Colours: GAME_DESIGN.md cast (blonde hair #F2C25C, eyes #3A7BD5, skin #F4D2B8, scrunchie aqua #1FD6F0).
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else \
    r'C:\Users\david\OneDrive\Desktop\BOUNCESTORM\art\blender'
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
TEX_DIR = os.path.join(ROOT, 'art', 'textures')

HU = 0.27
CZ = 1.62 - HU * 0.47                 # head centre height
RX, RY, RZ = HU * 0.36, HU * 0.42, HU * 0.50
CENTER = Vector((0, 0.005, CZ))
SKIN, HAIR, EYE, AQUA = '#F4D2B8', '#F2C25C', '#3A7BD5', '#1FD6F0'

# face texture frame (head-local metres): x -0.1..0.1, z -0.14..0.14
FX, FZ = 0.10, 0.14
TEX_RES = 1024


def load(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


# ---------------------------------------------------------------- head shape
CHIN = 1.5      # 0 = the original soft V jaw; 1.5 = firmer jaw and a defined chin for slow-mo close-ups (David 2026-12-21)


def head_point(u):
    """Unit-sphere point -> anime head surface, head-local (relative to CENTER)."""
    x, y, z = u.x * RX, u.y * RY, u.z * RZ
    zn = u.z
    if zn < 0.15:                                      # V-ish jaw; CHIN keeps it a little wider
        t = (0.15 - zn) / 1.15
        x *= 1.0 - (0.38 - 0.08 * CHIN) * t ** 1.3
        y *= 1.0 - 0.22 * t
        if y < 0:
            y -= 0.012 * t
    if zn > 0.2 and y > 0:                             # fuller back of skull
        y *= 1.06
    if y < 0:                                          # flatter anime face plane
        y *= 0.92
        g = math.exp(-((x / 0.010) ** 2 + ((z + 0.040) / 0.016) ** 2))
        y -= 0.006 * g                                 # small nose
        if CHIN:                                       # chin: front of the lower face forward and down
            g = math.exp(-((x / 0.024) ** 2 + ((z + 0.118) / 0.026) ** 2))
            y -= 0.008 * CHIN * g
            z -= 0.006 * CHIN * g
    return Vector((x, y, z))


def build_head(mat_skin, mat_face, mat_out):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=28, radius=1.0)
    for v in bm.verts:
        v.co = head_point(v.co.normalized())
    bm.normal_update()
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        c = f.calc_center_median()
        face = c.y < -0.03 and f.normal.y < -0.3 and -0.125 < c.z < 0.075
        f.material_index = 1 if face else 0
        f.smooth = True
        for lp in f.loops:
            co = lp.vert.co
            lp[uv].uv = ((co.x + FX) / (2 * FX), (co.z + FZ) / (2 * FZ))
    me = bpy.data.meshes.new('Player_Head')
    bm.to_mesh(me)
    bm.free()
    for m in (mat_skin, mat_face, mat_out):
        me.materials.append(m)
    ob = bpy.data.objects.new('Player_Head', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = CENTER
    sub = ob.modifiers.new('Subsurf', 'SUBSURF')
    sub.levels = sub.render_levels = 1
    outline(ob, 0.0035)
    return ob


def outline(ob, t):
    md = ob.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
    md.thickness, md.offset, md.use_flip_normals, md.material_offset = t, 1, True, 10


# ---------------------------------------------------------------- face texture
def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def paint_face(path):
    n = TEX_RES
    xs = -FX + (np.arange(n) + 0.5) / n * 2 * FX
    zs = -FZ + (np.arange(n) + 0.5) / n * 2 * FZ
    X, Z = np.meshgrid(xs, zs)                        # rows = z (v), cols = x (u)
    px = 2 * FX / n
    img = np.zeros((n, n, 4))

    def put(mask, col, alpha=1.0):
        a = np.clip(mask, 0, 1)[..., None] * alpha
        c = np.broadcast_to(col if np.ndim(col) == 3 else np.asarray(col)[None, None, :], (n, n, 3))
        img[..., :3] = img[..., :3] * (1 - a) + c * a
        img[..., 3:] = img[..., 3:] * (1 - a) + a

    def soft(d):                                      # signed distance (negative inside) -> coverage
        return np.clip(0.5 - d / (1.5 * px), 0, 1)

    def ell(cx, cz, rx, rz):
        r = np.sqrt(((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2)
        return (r - 1) * min(rx, rz)

    ink = rgb('#2A1410')
    for side in (1, -1):
        ex, ez = 0.035 * side, -0.012
        outer = side
        lid = ez + 0.0125 - 16.0 * (X - ex - 0.002 * outer) ** 2 + 0.0025 * outer * (X - ex) / 0.017
        below_lid = soft(Z - lid)
        sclera = soft(ell(ex, ez, 0.0168, 0.0175)) * below_lid
        put(sclera, rgb('#FFFFFF'))
        # iris: deep blue top -> bright bottom
        t = np.clip((Z - (ez - 0.016)) / 0.032, 0, 1)[..., None]
        iris_col = rgb('#7DB4FF') * (1 - t) + rgb('#1C3F7E') * t
        put(soft(ell(ex - 0.0015 * outer, ez - 0.0015, 0.0112, 0.0152)) * below_lid, iris_col)
        put(soft(ell(ex - 0.0015 * outer, ez - 0.0015, 0.0112, 0.0152) + 0.0018) * below_lid * 0,
            rgb(EYE))
        put(soft(ell(ex - 0.0015 * outer, ez - 0.0025, 0.0045, 0.0072)) * below_lid, rgb('#0E1A3A'))
        put(soft(ell(ex + 0.0035 * outer, ez + 0.0055, 0.0034, 0.0038)) * below_lid, rgb('#FFFFFF'))
        put(soft(ell(ex - 0.0055 * outer, ez - 0.0085, 0.0017, 0.0017)) * below_lid, rgb('#FFFFFF'))
        # upper lash line: thick band along the lid, flicked up at the outer corner
        dx = (X - ex) * outer
        band = (Z >= lid - 0.0006) & (Z <= lid + 0.0034 + 0.0016 * np.clip(dx / 0.018, 0, 1)) & \
               (dx > -0.0185) & (dx < 0.0195)
        put(band.astype(float), ink)
        wing = (dx > 0.016) & (dx < 0.024) & (Z > lid + 0.0005) & (Z < lid + 0.0045 + (dx - 0.016) * 0.5)
        put(wing.astype(float), ink)
        # lower lash: thin, outer half only
        low = soft(np.abs(ell(ex, ez, 0.0168, 0.0175)) - 0.0005) * (Z < ez - 0.006) * (dx > 0.004)
        put(low, ink, 0.85)
        # brow: confident, inner end slightly lower
        bx = X - ex
        brow_z = ez + 0.033 - 9.0 * bx ** 2 - 0.10 * (0.035 - np.abs(X))
        thick = 0.0017 * (1 - np.clip(dx / 0.02, -1, 1) * 0.4)
        brow = soft(np.abs(Z - brow_z) - thick) * (np.abs(bx) < 0.0165)
        put(brow, rgb('#B07A2E'))
        # cheek blush
        put(np.clip(1 - np.sqrt(((X - 0.046 * side) / 0.013) ** 2 + ((Z + 0.044) / 0.0065) ** 2), 0, 1),
            rgb('#F28C8C'), 0.35)
    # nose tick and smirk
    nose = soft(np.abs(X - 0.002) - 0.0007) * (Z > -0.048) * (Z < -0.041)
    put(nose, rgb('#B56E4C'), 0.8)
    mz = -0.072 + 18.0 * X ** 2 + 0.06 * X            # one corner lifts: a smirk
    mouth = soft(np.abs(Z - mz) - 0.0009) * (np.abs(X) < 0.0115)
    put(mouth, rgb('#7A2E2E'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = bpy.data.images.get('Player_Face') or bpy.data.images.new('Player_Face', n, n, alpha=True)
    if im.size[0] != n:
        im.scale(n, n)
    im.pixels.foreach_set(img.astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()
    return im


def face_mat(h, image):
    m = bpy.data.materials.get('Player_Face') or bpy.data.materials.new('Player_Face')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    base = h['srgb'](SKIN)
    sh = h['SHADOW']
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].color = tuple(base[i] * (0.45 + 0.55 * sh[i]) for i in range(3)) + (1,)
    e[1].position = 0.3
    e[1].color = base
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.interpolation = 'Linear'
    tex.extension = 'CLIP'
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(tex.outputs['Alpha'], mix.inputs['Factor'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['A'])
    nt.links.new(tex.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = base
    return m


# ---------------------------------------------------------------- hair
def hairline(theta):
    """Lowest head-local z the scalp cap reaches, by angle around the head (0 = face)."""
    t = abs(theta) / math.pi
    if t < 0.33:
        return 0.050 - (0.050 + 0.055) * (t / 0.33) ** 2
    return -0.055 - 0.075 * ((t - 0.33) / 0.67) ** 0.8


def build_cap(n_around=64, n_rows=18, grow=1.07):
    """Scalp cap as a clean grid from the crown down to the hairline, so its edge is one smooth curve."""
    bm = bmesh.new()
    off = Vector((0, 0.004, 0.006))
    top = bm.verts.new(head_point(Vector((0, 0, 1))) * grow + off)
    rows = []
    for j in range(1, n_rows + 1):
        ring = []
        for i in range(n_around):
            th = -math.pi + 2 * math.pi * i / n_around
            lat_lo = math.asin(max(min(hairline(th) / (RZ * grow), 0.99), -0.99))
            lat = math.pi / 2 - (math.pi / 2 - lat_lo) * (j / n_rows)
            u = Vector((math.sin(th) * math.cos(lat), -math.cos(th) * math.cos(lat), math.sin(lat)))
            ring.append(bm.verts.new(head_point(u) * grow + off))
        rows.append(ring)
    for i in range(n_around):
        bm.faces.new((top, rows[0][(i + 1) % n_around], rows[0][i]))
    for j in range(n_rows - 1):
        for i in range(n_around):
            k = (i + 1) % n_around
            bm.faces.new((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    return bm


def strand(points, radii, res=6, bevel_res=2):
    cu = bpy.data.curves.new('strand', 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = res
    cu.bevel_depth = 1.0
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for bp, p, r in zip(sp.bezier_points, points, radii):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = r
    ob = bpy.data.objects.new('strand', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return bm


def front_y(x, z, grow=1.07):
    """Head-local y of the face surface at (x, z), slightly grown (for strand roots on the scalp)."""
    k = 1 - (x / (RX * grow)) ** 2 - (z / (RZ * grow)) ** 2
    return -RY * 0.92 * grow * math.sqrt(max(k, 0.02))


def build_strands():
    parts = []
    # bangs: 7 chunky locks over the forehead, centre one longest
    for i, x in enumerate([-0.066, -0.045, -0.023, 0.0, 0.023, 0.045, 0.066]):
        c = abs(x) / 0.066
        zr = 0.085 - 0.01 * c
        tip_z = -0.004 + 0.028 * c ** 1.3 + (0.006 if i % 2 else 0)
        y0 = front_y(x, zr)
        pts = [Vector((x * 0.7, front_y(x * 0.7, 0.112, 1.0) + 0.02, 0.112)),
               Vector((x * 1.02, y0 - 0.012, zr - 0.012)),
               Vector((x * 1.12 + 0.004 * (1 if x > 0 else -1), front_y(x, 0.02) - 0.018, tip_z + 0.022)),
               Vector((x * 1.16 + 0.006 * (1 if x > 0 else -1), front_y(x, 0.0) - 0.012, tip_z))]
        parts.append(strand(pts, [0.014, 0.020, 0.013, 0.0]))
    # side locks framing the face down to the jaw
    for s in (1, -1):
        pts = [Vector((0.072 * s, -0.035, 0.07)), Vector((0.094 * s, -0.062, 0.0)),
               Vector((0.088 * s, -0.058, -0.075)), Vector((0.074 * s, -0.052, -0.135))]
        parts.append(strand(pts, [0.022, 0.021, 0.015, 0.0]))
    # high whip ponytail: three clumps out of the tie, rising, then sweeping down with a flick
    tie = Vector((0, 0.082, 0.112))
    clumps = [
        ([(0, 0.07, 0.10), (0, 0.13, 0.13), (0, 0.205, 0.095), (0.005, 0.255, -0.02), (0.03, 0.275, -0.15),
          (0.07, 0.255, -0.27), (0.115, 0.205, -0.35)], [0.03, 0.046, 0.056, 0.056, 0.046, 0.026, 0.0]),
        ([(-0.012, 0.07, 0.10), (-0.018, 0.125, 0.125), (-0.03, 0.19, 0.08), (-0.035, 0.235, -0.03),
          (-0.02, 0.255, -0.16), (0.01, 0.24, -0.25)], [0.026, 0.038, 0.044, 0.04, 0.026, 0.0]),
        ([(0.012, 0.07, 0.10), (0.02, 0.125, 0.128), (0.035, 0.195, 0.085), (0.05, 0.24, -0.02),
          (0.085, 0.25, -0.12), (0.125, 0.225, -0.19)], [0.026, 0.036, 0.042, 0.036, 0.022, 0.0]),
    ]
    for pts, rad in clumps:
        parts.append(strand([Vector(p) for p in pts], rad, res=8))
    return parts, tie


def build_hair(mat_hair, mat_aqua, mat_out):
    bm = build_cap()
    strands, tie = build_strands()
    me = bpy.data.meshes.new('Player_Hair')
    bm.to_mesh(me)
    bm.free()
    for s in strands:
        t = bpy.data.meshes.new('t')
        s.to_mesh(t)
        s.free()
        b2 = bmesh.new()
        b2.from_mesh(me)
        b2.from_mesh(t)
        b2.to_mesh(me)
        b2.free()
        bpy.data.meshes.remove(t)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat_hair)
    me.materials.append(mat_out)
    ob = bpy.data.objects.new('Player_Hair', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = CENTER
    sol = ob.modifiers.new('Thickness', 'SOLIDIFY')       # gives the scalp cap a rim; strands are closed tubes
    sol.thickness, sol.offset = 0.006, -1
    outline(ob, 0.0035)
    # scrunchie on the tie
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=16, radius1=0.001, radius2=0.001, depth=0.001)
    bm.free()
    tor = bpy.data.meshes.new('Player_Scrunchie')
    bm = bmesh.new()
    R, r = 0.034, 0.014
    rings = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        ring = []
        for j in range(8):
            b = 2 * math.pi * j / 8
            wob = 1 + 0.18 * math.sin(5 * a)              # puffy fabric look
            ring.append(bm.verts.new(((R + r * wob * math.cos(b)) * math.cos(a),
                                      (R + r * wob * math.cos(b)) * math.sin(a), r * wob * math.sin(b))))
        rings.append(ring)
    for i in range(16):
        for j in range(8):
            bm.faces.new((rings[i][j], rings[(i + 1) % 16][j], rings[(i + 1) % 16][(j + 1) % 8], rings[i][(j + 1) % 8]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(tor)
    bm.free()
    tor.materials.append(mat_aqua)
    tor.materials.append(mat_out)
    so = bpy.data.objects.new('Player_Scrunchie', tor)
    bpy.context.scene.collection.objects.link(so)
    axis = Vector((0, 0.75, 0.66)).normalized()
    so.matrix_world = Matrix.Translation(CENTER + tie) @ axis.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    outline(so, 0.003)
    return ob, so


# ---------------------------------------------------------------- build + renders
def build():
    blk = load('build_player_blockout.py')
    h = load('build_pickups.py')
    blk['build'](include_head=False, body_hex=SKIN)
    for o in bpy.data.objects:
        if o.name.startswith(('Ruler', 'RulerNum')):
            o.hide_render = True
            o.hide_viewport = True
    skin = bpy.data.materials['Player_Skin']
    out = h['outline_mat']()
    img = paint_face(os.path.join(TEX_DIR, 'player_face.png'))
    head = build_head(skin, face_mat(h, img), out)
    hair, scr = build_hair(h['toon_mat']('Player_Hair', HAIR), h['toon_mat']('Player_Aqua', AQUA), out)
    root = bpy.data.objects['PlayerBlockout']
    for o in (head, hair, scr):
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
    return {"head": head.name, "hair": hair.name, "hair_faces": len(hair.data.polygons)}


def head_turnaround(path, views=(0, 35, 90, 150), size=(560, 680)):
    """Close-up renders around the head (degrees, 0 = front), composited side by side into one PNG."""
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name in ('HeadRig', 'HeadCam', 'HeadSun') or o.name.startswith(('PlayerBlockout_Side', 'PlayerBlockout_Back', 'Cam', 'Sun')):
            bpy.data.objects.remove(o, do_unlink=True)
    rig = bpy.data.objects.new('HeadRig', None)
    sc.collection.objects.link(rig)
    rig.location = CENTER + Vector((0, 0, -0.03))
    cam = bpy.data.objects.new('HeadCam', bpy.data.cameras.new('HeadCam'))
    sc.collection.objects.link(cam)
    cam.data.lens = 85
    cam.parent = rig
    cam.location = (0, -1.25, 0.06)
    cam.rotation_euler = (math.radians(87), 0, 0)
    sun = bpy.data.objects.new('HeadSun', bpy.data.lights.new('HeadSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle = 4, 0.0
    sun.parent = rig
    sun.rotation_euler = (math.radians(50), 0, math.radians(-40))
    sc.camera = cam
    w = sc.world
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = 'Standard'
    tiles = []
    tmp = os.path.join(os.path.dirname(path), '_tile.png')
    for deg in views:
        rig.rotation_euler = (0, 0, math.radians(deg))
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp, check_existing=False)
        a = np.array(im.pixels[:], dtype=np.float32).reshape(size[1], size[0], 4)
        tiles.append(a)
        bpy.data.images.remove(im)
    os.remove(tmp)
    sheet = np.concatenate(tiles, axis=1)
    out = bpy.data.images.new('head_sheet', sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw, out.file_format = path, 'PNG'
    out.save()
    bpy.data.images.remove(out)
    return path
