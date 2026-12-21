# Player outfit on the approved body + head: white sport crop top and shorts with aqua dots and navy trim,
# aqua wrist floats, aqua sun visor (GAME_DESIGN.md cast / ART_BIBLE.md §7).
# Run inside Blender: ns = {'__file__': r"...\build_player_outfit.py"}; exec(open(ns['__file__']).read(), ns); ns['build']()
# Clothes are cut from the body surface itself (clean plane cuts, then pushed out a few mm), so they fit exactly
# and can share the body's skin weights when rigged.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else \
    r'C:\Users\david\OneDrive\Desktop\BOUNCESTORM\art\blender'
WHITE, AQUA, NAVY = '#F7F8FC', '#1FD6F0', '#1E2A5C'


def load(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


# ---------------------------------------------------------------- materials
def dots_mat(h, name='Player_Cloth', base_hex=WHITE, dot_hex=AQUA, scale=26.0, radius=0.24):
    """Toon cloth with a polka-dot pattern in object space (2-step shade, same look as toon_mat)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    sh = h['SHADOW']
    e = ramp.color_ramp.elements
    e[0].color = tuple(0.45 + 0.55 * sh[i] for i in range(3)) + (1,)
    e[1].position, e[1].color = 0.3, (1, 1, 1, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.voronoi_dimensions = '3D'
    vor.inputs['Scale'].default_value = scale
    vor.inputs['Randomness'].default_value = 0.0
    lt = nt.nodes.new('ShaderNodeMath')
    lt.operation = 'LESS_THAN'
    lt.inputs[1].default_value = radius
    pick = nt.nodes.new('ShaderNodeMix')
    pick.data_type = 'RGBA'
    pick.inputs['A'].default_value = h['srgb'](base_hex)
    pick.inputs['B'].default_value = h['srgb'](dot_hex)
    shade = nt.nodes.new('ShaderNodeMix')
    shade.data_type = 'RGBA'
    shade.blend_type = 'MULTIPLY'
    shade.inputs['Factor'].default_value = 1.0
    em = nt.nodes.new('ShaderNodeEmission')
    L(tc.outputs['Object'], vor.inputs['Vector'])
    L(vor.outputs['Distance'], lt.inputs[0])
    L(lt.outputs[0], pick.inputs['Factor'])
    L(dif.outputs[0], s2r.inputs[0])
    L(s2r.outputs['Color'], ramp.inputs['Fac'])
    L(pick.outputs['Result'], shade.inputs['A'])
    L(ramp.outputs['Color'], shade.inputs['B'])
    L(shade.outputs['Result'], em.inputs['Color'])
    L(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = h['srgb'](base_hex)
    return m


def outline(ob, t):
    md = ob.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
    md.thickness, md.offset, md.use_flip_normals, md.material_offset = t, 1, True, 10


# ---------------------------------------------------------------- garments cut from the body
def body_bmesh(body):
    md = body.modifiers.get('PREVIEW_Outline')
    if md:
        md.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    me.transform(body.matrix_world)
    if md:
        md.show_viewport = True
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return bm


def garment(body, name, planes, keep, trim, push, mats, smooth=None):
    bm = body_bmesh(body)
    for co, no in planes:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-5)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    if smooth:                                          # fabric spans hollows instead of hugging them
        region, iters = smooth
        inner = [v for v in bm.verts if region(v.co) and not v.is_boundary]
        for _ in range(iters):
            bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    # keep every point at least `push` outside the body, so the fabric never sinks into it
    ref = body_bmesh(body)
    tree = BVHTree.FromBMesh(ref)
    for v in bm.verts:
        loc, nor, _, _ = tree.find_nearest(v.co)
        if loc is not None and (v.co - loc).dot(nor) < push:
            v.co = loc + nor * push
    ref.free()
    bm.normal_update()
    for f in bm.faces:
        f.material_index = 1 if trim(f.calc_center_median()) else 0
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    th = ob.modifiers.new('Thickness', 'SOLIDIFY')
    th.thickness, th.offset = 0.0025, -1
    outline(ob, 0.006)
    return ob


def X(x):
    return ((x, 0, 0), (1, 0, 0))


def Z(z):
    return ((0, 0, z), (0, 0, 1))


def crop_top(body, mats):
    HEM, ARM, NECK, SHOULDER = 1.072, 1.17, 1.245, 1.335

    def keep(c):
        ax = abs(c.x)
        if HEM <= c.z <= ARM:
            return ax <= 0.150
        if ARM < c.z <= NECK:
            return ax <= 0.125
        if NECK < c.z <= SHOULDER:                       # straps over the shoulders
            return 0.050 <= ax <= 0.105
        return False

    def trim(c):
        return c.z < HEM + 0.016 or c.z > NECK - 0.010   # navy hem band, navy neckline + straps

    planes = [Z(HEM), Z(ARM), Z(NECK), Z(SHOULDER), Z(HEM + 0.016), Z(NECK - 0.010)]
    for s in (1, -1):
        planes += [X(0.150 * s), X(0.125 * s), X(0.105 * s), X(0.050 * s)]
    def chest(co):
        return abs(co.x) < 0.125 and co.y < 0.0 and HEM + 0.02 < co.z < NECK - 0.012

    return garment(body, 'Player_Top', planes, keep, trim, 0.0045, mats, smooth=(chest, 40))


def shorts(body, mats):
    LEG, WAIST = 0.705, 0.965

    def keep(c):
        return LEG <= c.z <= WAIST and abs(c.x) < 0.25

    def trim(c):
        return c.z > WAIST - 0.022 or c.z < LEG + 0.016  # waistband + leg hems

    planes = [Z(LEG), Z(WAIST), Z(WAIST - 0.022), Z(LEG + 0.016)]
    return garment(body, 'Player_Shorts', planes, keep, trim, 0.005, mats)


# ---------------------------------------------------------------- accessories
def puffy_ring(name, R, r, n=20, m=10, puff=0.12, lobes=6):
    bm = bmesh.new()
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        w = 1 + puff * math.cos(lobes * a)
        ring = []
        for j in range(m):
            b = 2 * math.pi * j / m
            rr = r * w
            ring.append(bm.verts.new(((R + rr * math.cos(b)) * math.cos(a), (R + rr * math.cos(b)) * math.sin(a),
                                      rr * math.sin(b))))
        rings.append(ring)
    for i in range(n):
        for j in range(m):
            bm.faces.new((rings[i][j], rings[(i + 1) % n][j], rings[(i + 1) % n][(j + 1) % m], rings[i][(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def wrist_floats(mats):
    obs = []
    for s, side in ((1, 'L'), (-1, 'R')):
        me = puffy_ring(f'Player_Float.{side}', 0.044, 0.021)
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(f'Player_Float.{side}', me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (0.585 * s, 0.010, 1.250)
        ob.rotation_euler = (0, math.radians(90), 0)       # ring axis along the arm
        outline(ob, 0.004)
        obs.append(ob)
    return obs


def visor(hd, mats):
    """Sun visor: an open-backed band around the head over the hair, with a front brim tilted down."""
    RZ, CENTER = hd['RZ'], hd['CENTER']
    n = 48
    bm = bmesh.new()

    def surf(th, zb, grow):
        uz = max(min(zb / (hd['RZ'] * grow), 0.99), -0.99)
        k = math.sqrt(1 - uz * uz)
        return hd['head_point'](Vector((math.sin(th) * k, -math.cos(th) * k, uz))) * grow

    span = math.radians(125)                              # band covers front and sides; elastic strap behind
    band_lo, band_hi, brim = [], [], []
    for i in range(n + 1):
        th = -span + 2 * span * i / n
        t = abs(th) / span
        zb = 0.078 - 0.030 * t
        grow = 1.17 - 0.06 * t
        lo, hi = surf(th, zb - 0.016, grow), surf(th, zb + 0.016, grow)
        band_lo.append(bm.verts.new(lo))
        band_hi.append(bm.verts.new(hi))
        a = min(abs(th) / math.radians(80), 1.0)
        reach = 0.095 * (1 - a * a) ** 0.6 + 0.006       # never zero: no collapsed slivers
        out = Vector((math.sin(th), -math.cos(th), 0))
        brim.append(bm.verts.new(lo + out * reach + Vector((0, 0, -0.30 * reach))))
    for i in range(n):
        bm.faces.new((band_lo[i], band_lo[i + 1], band_hi[i + 1], band_hi[i]))
        if abs(-span + 2 * span * (i + 0.5) / n) < math.radians(80):
            bm.faces.new((band_lo[i], brim[i], brim[i + 1], band_lo[i + 1]))
    # elastic strap round the back, under the ponytail
    strap = []
    for i in range(17):
        th = span + (2 * math.pi - 2 * span) * i / 16
        zb = 0.048
        strap.append((bm.verts.new(surf(th, zb - 0.006, 1.11)), bm.verts.new(surf(th, zb + 0.006, 1.11))))
    for i in range(16):
        bm.faces.new((strap[i][0], strap[i + 1][0], strap[i + 1][1], strap[i][1]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new('Player_Visor')
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new('Player_Visor', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = CENTER
    sol = ob.modifiers.new('Thickness', 'SOLIDIFY')
    sol.thickness, sol.offset = 0.005, 0
    outline(ob, 0.003)
    return ob


# ---------------------------------------------------------------- build
def build():
    hd = load('build_player_head.py')
    hd['build']()
    h = load('build_pickups.py')
    out = h['outline_mat']()
    cloth = dots_mat(h)
    navy = h['toon_mat']('Player_Navy', NAVY)
    aqua = bpy.data.materials.get('Player_Aqua') or h['toon_mat']('Player_Aqua', AQUA)
    body = bpy.data.objects['PlayerBlockout_Fused']
    parts = [crop_top(body, [cloth, navy, out]), shorts(body, [cloth, navy, out])]
    parts += wrist_floats([aqua, out])
    parts.append(visor(hd, [aqua, out]))
    root = bpy.data.objects['PlayerBlockout']
    for o in parts:
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
    return {o.name: len(o.data.polygons) for o in parts}


def hero(path, size=(1000, 1400)):
    """Low three-quarter perspective shot of the front figure only."""
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.startswith(('PlayerBlockout_Side', 'PlayerBlockout_Back', 'HeroCam', 'HeroSun', 'Cam', 'Sun',
                              'HeadRig', 'HeadCam', 'HeadSun')):
            bpy.data.objects.remove(o, do_unlink=True)
    cam = bpy.data.objects.new('HeroCam', bpy.data.cameras.new('HeroCam'))
    sc.collection.objects.link(cam)
    cam.data.lens = 55
    pos, tgt = Vector((-1.55, -3.3, 0.62)), Vector((0, 0, 0.88))
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('HeroSun', bpy.data.lights.new('HeroSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle = 4, 0.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
