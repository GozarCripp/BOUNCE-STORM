"""Shared steps for bosses 2 and up, built on Boss 1's script.

`base(n)` loads build_boss1.py with every "Boss1" renamed to "Boss<n>", so its generic tools (figure sheets, battle
ring, game-mesh helpers, atlas patches, pose helpers, FBX export) work on the new boss's objects and files. The
boss's own script supplies her face, hair, outfit and pose and calls the steps here.

Used from build_boss2.py / build_boss3.py; nothing here is run directly.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.normpath(os.path.join(HERE, '..', 'renders'))


def base(n):
    src = open(os.path.join(HERE, 'build_boss1.py'), encoding='utf-8').read()
    src = src.replace('Boss1', f'Boss{n}').replace('boss1', f'boss{n}')
    ns = {'__file__': os.path.join(HERE, 'build_boss1.py')}
    exec(src, ns)
    ns['N'] = n
    return ns


def empty_scene():
    """A new boss file starts from Blender's default scene: clear it."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


# ---------------------------------------------------------------- face texture
def paint_face(B, path, eye_top, eye_bottom, brow, lid=0.0055, glance=0.003, brow_lift=(0.009, 0.0),
               brow_curve=(12.0, 7.0), brow_thick=0.0015, mouth='smug', blush=0.4, lash='#2A1410', n=1024):
    """Boss 1's face painter with the expression as settings. `lid` = how far above the eye centre the upper lid
    sits (0.0055 half-lidded, 0.012 open); brow_lift / brow_curve are (her left, her right);
    mouth: 'smug' closed smile, 'grin' open laughing mouth with teeth, 'flat' short level line."""
    H = B['H']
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

    ink = rgb(lash)
    for side in (1, -1):
        ex, ez = 0.035 * side, -0.012
        outer = side
        lid_z = ez + lid - 9.0 * (X - ex - 0.002 * outer) ** 2 + 0.0030 * outer * (X - ex) / 0.017
        below = soft(Z - lid_z)
        put(soft(ell(ex, ez, 0.0172, 0.0165)) * below, rgb('#FFFFFF'))
        t = np.clip((Z - (ez - 0.016)) / 0.030, 0, 1)[..., None]
        iris = rgb(eye_top) * (1 - t) + rgb(eye_bottom) * t
        ix = ex - glance * outer
        put(soft(ell(ix, ez - 0.002, 0.0110, 0.0145)) * below, iris)
        put(soft(ell(ix, ez - 0.003, 0.0042, 0.0068)) * below, rgb('#0B1220'))
        put(soft(ell(ix + 0.0035 * outer, ez + 0.0015, 0.0030, 0.0030)) * below, rgb('#FFFFFF'))
        put(soft(ell(ix - 0.005 * outer, ez - 0.0085, 0.0016, 0.0016)) * below, rgb('#FFFFFF'))
        dx = (X - ex) * outer
        band = (Z >= lid_z - 0.0006) & (Z <= lid_z + 0.0038 + 0.0018 * np.clip(dx / 0.018, 0, 1)) & \
               (dx > -0.0190) & (dx < 0.0200)
        put(band.astype(float), ink)
        wing = (dx > 0.017) & (dx < 0.027) & (Z > lid_z + 0.0005) & (Z < lid_z + 0.0050 + (dx - 0.017) * 0.6)
        put(wing.astype(float), ink)
        low = soft(np.abs(ell(ex, ez, 0.0172, 0.0165)) - 0.0005) * (Z < ez - 0.007) * (dx > 0.006)
        put(low, ink, 0.8)
        bx = X - ex
        k = 0 if side > 0 else 1
        brow_z = ez + 0.030 + brow_lift[k] - brow_curve[k] * bx ** 2 - 0.08 * (0.035 - np.abs(X))
        thick = brow_thick * (1 - np.clip(dx / 0.02, -1, 1) * 0.4)
        put(soft(np.abs(Z - brow_z) - thick) * (np.abs(bx) < 0.0165), rgb(brow))
        if blush:
            put(np.clip(1 - np.sqrt(((X - 0.047 * side) / 0.013) ** 2 + ((Z + 0.044) / 0.006) ** 2), 0, 1),
                rgb('#F28CA8'), blush)
    shade = rgb(B['SKIN']) * 0.72
    put(soft(np.abs(X - 0.002) - 0.0007) * (Z > -0.048) * (Z < -0.041), shade, 0.8)
    if mouth == 'smug':
        mz = -0.071 + 34.0 * X ** 2 + 0.10 * X
        put(soft(np.abs(Z - mz) - 0.0010) * (np.abs(X) < 0.016), rgb('#8A2E44'))
    elif mouth == 'flat':
        put(soft(np.abs(Z + 0.070) - 0.0009) * (np.abs(X) < 0.009), rgb('#8A2E44'))
    elif mouth == 'grin':
        top = -0.063 + 9.0 * X ** 2                      # upper lip: corners turned up
        inside = soft(ell(0.0, -0.064, 0.0215, 0.0165)) * soft(Z - top)
        put(inside, rgb('#5E1626'))
        put(inside * soft(top - 0.0058 - Z) * 0 + inside * (Z > top - 0.0058), rgb('#FFFFFF'))     # upper teeth
        put(inside * soft(ell(0.0, -0.078, 0.012, 0.0075)), rgb('#E0607A'))                        # tongue
        put(soft(np.abs(Z - top) - 0.0009) * (np.abs(X) < 0.0225), rgb('#5E1626'))
    name = f"Boss{B['N']}_Face"
    im = bpy.data.images.get(name) or bpy.data.images.new(name, n, n, alpha=True)
    im.pixels.foreach_set(img.astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    return im


def head_base(B, face):
    """Step a, common part: shared body in her skin tone, head with her painted face. Returns (root, head, out)."""
    n = B['N']
    H, PK = B['H'], B['PK']
    H['SKIN'] = B['SKIN']
    blk = B['load']('build_player_blockout.py')
    blk['build'](include_head=False, body_hex=B['SKIN'])
    for o in bpy.data.objects:
        if o.name.startswith(('Ruler', 'RulerNum')):
            o.hide_render = o.hide_viewport = True
    skin = bpy.data.materials['Player_Skin']
    skin.name = f'Boss{n}_Skin'
    out = PK['outline_mat']()
    img = paint_face(B, os.path.join(B['TEX_DIR'], f'boss{n}_face.png'), **face)
    fm = H['face_mat'](PK, img)
    fm.name = f'Boss{n}_Face'
    head = H['build_head'](skin, fm, out)
    head.name = head.data.name = f'Boss{n}_Head'
    root = bpy.data.objects['PlayerBlockout']
    root.name = f'Boss{n}'
    bpy.data.objects['PlayerBlockout_Fused'].name = f'Boss{n}_Body'
    return root, head, out


def adopt(B, obs):
    root = bpy.data.objects[f"Boss{B['N']}"]
    for o in obs:
        if o.parent is None:
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    return {o.name: tri(o) for o in obs}


def blob(bm, centre, radii, slot=0, u=12, v=8, rot=Matrix()):
    s = bmesh.new()
    bmesh.ops.create_uvsphere(s, u_segments=u, v_segments=v, radius=1.0)
    bmesh.ops.transform(s, matrix=Matrix.Translation(centre) @ rot @ Matrix.Diagonal((*radii, 1)), verts=s.verts)
    for f in s.faces:
        f.material_index = slot
    me = bpy.data.meshes.new('t')
    s.to_mesh(me)
    s.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def add_bm(bm, src, slot=None):
    if slot is not None:
        for f in src.faces:
            f.material_index = slot
    me = bpy.data.meshes.new('t')
    src.to_mesh(me)
    src.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def prop(B, name, bm, mats, loc=(0, 0, 0), outline=0.003, smooth=True):
    """A preview accessory object from a bmesh: materials + outline slot last, outline shell."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in list(mats) + [B['PK']['outline_mat']()]:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    B['H']['outline'](ob, outline)
    return ob


def drop(prefixes):
    for o in list(bpy.data.objects):
        if o.name.startswith(tuple(prefixes)):
            m = o.data
            bpy.data.objects.remove(o)
            if m is not None and m.users == 0:
                bpy.data.meshes.remove(m)


def head_sheet(B, path, cam_y=-1.95, cam_z=-0.02, **kw):
    """B['turnaround'] with the camera distance as a setting (long hair needs more room)."""
    src = open(os.path.join(HERE, 'build_player_head.py'), encoding='utf-8').read()
    src = src.replace("cam.location = (0, -1.25, 0.06)", f"cam.location = (0, {cam_y}, {cam_z})")
    ns = {'__file__': os.path.join(HERE, 'build_player_head.py')}
    exec(src, ns)
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = B['PK']['srgb']('#9FD8EF')
    body = bpy.data.objects[f"Boss{B['N']}_Body"]
    body.hide_render = True
    try:
        r = ns['head_turnaround'](path, **kw)
    finally:
        body.hide_render = False
    for n in ('HeadRig', 'HeadCam', 'HeadSun'):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o)
    return r


# ---------------------------------------------------------------- striped cloth
STRIPE = 0.036          # metres for one pair of stripes, measured up the body


def stripes_mat(B, name, a_hex, b_hex, period=STRIPE):
    """Toon cloth with level stripes in object space (the garments are built in world space, so Z is height)."""
    PK = B['PK']
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Object'], sep.inputs[0])
    mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1.0 / period
    L(sep.outputs['Z'], mul.inputs[0])
    fr = N('ShaderNodeMath'); fr.operation = 'FRACT'
    L(mul.outputs[0], fr.inputs[0])
    lt = N('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.5
    L(fr.outputs[0], lt.inputs[0])
    pick = N('ShaderNodeMix'); pick.data_type = 'RGBA'
    pick.inputs['A'].default_value = PK['srgb'](a_hex)
    pick.inputs['B'].default_value = PK['srgb'](b_hex)
    L(lt.outputs[0], pick.inputs['Factor'])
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
    L(shade.outputs['Result'], em.inputs['Color'])
    L(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = PK['srgb'](a_hex)
    return m


def body_ray(body, origin, direction):
    """First hit of a ray on the preview body (world space): (point, normal) or (None, None)."""
    from mathutils.bvhtree import BVHTree
    O = {'__file__': os.path.join(HERE, 'build_player_outfit.py')}
    exec(open(O['__file__'], encoding='utf-8').read(), O)
    ref = O['body_bmesh'](body)
    hit = BVHTree.FromBMesh(ref).ray_cast(Vector(origin), Vector(direction))
    ref.free()
    return hit[0], hit[1]


# ---------------------------------------------------------------- game mesh helpers
STRIPE_Z0, STRIPE_SPAN = 0.6, 1.0       # atlas v 0..1 covers this height range (m) in the striped left 3/4


def game_hair(B, G, parts_fn, chains):
    """Low hair from the boss's own parts function. `chains` = {prefix: number of parts at the END of the list that
    ride that spring chain}; their vertex range is stored on the object as chain_<prefix>."""
    H = B['H']
    orig = H['strand']
    H['strand'] = lambda pts, rad, res=6, **_: orig(pts, rad, res=max(1, res // 3) if res > 3 else 1, bevel_res=1)
    orig_cap = H['build_cap']
    H['build_cap'] = lambda *a, **k: orig_cap(n_around=24, n_rows=7)
    try:
        parts = parts_fn()
    finally:
        H['strand'], H['build_cap'] = orig, orig_cap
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
    me.transform(Matrix.Translation(B['CENTER']))
    for p in me.polygons:
        p.use_smooth = True
    ob = G['new_obj']('Game_Hair', me)
    end = sum(counts)
    for prefix, n in reversed(list(chains.items())):
        start = end - sum(counts[len(counts) - n:]) if n else end
        ob['chain_' + prefix] = (start, end)
        counts = counts[:len(counts) - n]
        end = start
    return ob


def stripe_uv(ob, slot=0):
    """Faces in `slot` read the striped part of the atlas by their height, so stripes stay level like the preview."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uvd = me.uv_layers.active.data
    for p in me.polygons:
        if p.material_index != slot:
            continue
        for li, vi in zip(p.loop_indices, p.vertices):
            z = (ob.matrix_world @ me.vertices[vi].co).z
            uvd[li].uv = (0.37, (z - STRIPE_Z0) / STRIPE_SPAN)


def paint_stripes(G, B, img, a_hex, b_hex, period=STRIPE):
    """Left 3/4 of the atlas: level stripes matching stripes_mat (b where fract(z / period) < 0.5)."""
    size = img.size[0]
    px = np.array(img.pixels[:]).reshape(size, size, 4)
    z = STRIPE_Z0 + (np.arange(size) + 0.5) / size * STRIPE_SPAN
    is_b = np.mod(z / period, 1.0) < 0.5
    a, b = (G['to_srgb'](B['PK']['srgb'](h)[:3]) for h in (a_hex, b_hex))
    rows = np.where(is_b[:, None], np.asarray(b)[None, :], np.asarray(a)[None, :])
    px[:, :int(size * 0.75), :3] = rows[:, None, :]
    px[..., 3] = 1.0
    img.pixels[:] = px.ravel()


def low_ring(B, G):
    """Game copies of the battle ring and turrets (Boss 1's low settings), pivots kept."""
    B['battle_ring'](P='LowRing_', nu=32, nv=10, hull=32, parent=False)
    ring = [G['accessory']('LowRing_Ring', 'Game_Ring')]
    for s in 'LR':
        ring += [G['accessory'](f'LowRing_TurretBase.{s}', f'Game_TurretBase.{s}'),
                 G['accessory'](f'LowRing_Turret.{s}', f'Game_Turret.{s}', decimate=0.7)]
    return ring


def finish_ring():
    for s in 'LR':
        for n in (f'Game_TurretBase.{s}', f'Game_Turret.{s}'):
            o = bpy.data.objects[n]
            piv = bpy.data.objects[n.replace('Game_', 'LowRing_')].matrix_world.translation.copy()
            o.data.transform(Matrix.Translation(-piv))
            o.location = piv
    drop(('LowRing_',))


def game_report(G):
    obs = [o for o in G['col']().objects if o.type == 'MESH']
    mats = sorted({sl.material.name for o in obs for sl in o.material_slots})
    return {'tris': {o.name: G['tris'](o) for o in obs}, 'total': sum(G['tris'](o) for o in obs), 'materials': mats}


# ---------------------------------------------------------------- skeleton and skinning
def skeleton(B, chains):
    """The player's skeleton without ponytail and soft bones, plus one 4-bone spring chain per entry of
    `chains` = {prefix: 5 world points}, parented to the Head."""
    G = B['load']('build_player_game.py')
    n = B['N']
    src = B['player_rig_source']()[0]
    old = bpy.data.objects.get(f'Boss{n}Skeleton')
    if old:
        arm = old.data
        bpy.data.objects.remove(old)
        bpy.data.armatures.remove(arm)
    sk = src.copy()
    sk.data = src.data.copy()
    sk.name = sk.data.name = f'Boss{n}Skeleton'
    sk.animation_data_clear()
    for b in sk.pose.bones:
        for c in list(b.constraints):
            b.constraints.remove(c)
    G['col']().objects.link(sk)
    sk.hide_render = sk.hide_viewport = False
    sk.data.pose_position = 'REST'
    G['activate'](sk)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = sk.data.edit_bones
    for b in [b for b in eb if b.name.startswith(('Ponytail', 'Soft'))]:
        eb.remove(b)
    inv = sk.matrix_world.inverted()
    for prefix, pts in chains.items():
        parent = eb['Head']
        for k in range(len(pts) - 1):
            b = eb.new(f'{prefix}{k + 1}')
            b.head, b.tail = inv @ pts[k], inv @ pts[k + 1]
            b.roll = 0.0
            b.parent = parent
            b.use_connect = k > 0
            b.use_deform = True
            parent = b
    bpy.ops.object.mode_set(mode='OBJECT')
    sk.data.pose_position = 'POSE'
    return sk


def chain_weights(G, ob, chains, reach=0.20):
    """Hair vertices in a chain's range blend down its bones by how far along the chain they sit; the rest of
    the hair is rigid to the Head."""
    per = [{'Head': 1.0} for _ in ob.data.vertices]
    n = 0
    for prefix, pts in chains.items():
        lo, hi = ob['chain_' + prefix]
        segs = len(pts) - 1
        for vi in range(lo, hi):
            p = ob.matrix_world @ ob.data.vertices[vi].co
            best = None
            for i in range(segs):
                a, b = pts[i], pts[i + 1]
                ab = b - a
                t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
                d = (a + ab * t - p).length
                if best is None or d < best[0]:
                    best = (d, i + t)
            d, s_ = best
            if d > reach or s_ < 0.02:
                continue
            w = {'Head': max(0.0, 1.0 - s_ / 0.5)}
            for k in range(segs):
                w[f'{prefix}{k + 1}'] = max(0.0, 1.0 - abs(s_ - (k + 0.5)))
            per[vi] = w
            n += 1
    G['set_weights'](ob, per)
    return n


def skin(B, chains, from_body, rigid, soft=('Game_Body',)):
    """Step e. from_body: game meshes that take the shared body's weights; rigid: {object: bone};
    soft: meshes that get the two upper-arm soft bones."""
    G = B['load']('build_player_game.py')
    n = B['N']
    _, fused, phead = B['player_rig_source']()
    sk = skeleton(B, chains)
    O = bpy.data.objects
    rep = {}
    for name in from_body:
        rep[name] = G['transfer_weights'](fused, O[name], skip=('ARMATURE', 'SOLIDIFY', 'SUBSURF', 'CORRECTIVE_SMOOTH'))
    rep['Game_Head'] = G['transfer_weights'](phead, O['Game_Head'], skip=('ARMATURE', 'SOLIDIFY', 'SUBSURF'))
    for side in 'LR':
        rep[f'Game_Hand.{side}'] = G['auto_weights'](O[f'Game_Hand.{side}'], sk)
    rep['chain_verts'] = chain_weights(G, O['Game_Hair'], chains)
    for name, bone in rigid.items():
        rep[name] = G['rigid_weights'](O[name], bone)
    skinned = list(from_body) + ['Game_Head', 'Game_Hand.L', 'Game_Hand.R', 'Game_Hair'] + list(rigid)
    bones = {b.name for b in sk.data.bones}
    for name in skinned:
        o = O[name]
        if not any(g.name not in bones for g in o.vertex_groups):
            continue
        per = G['read_weights'](o)
        for w in per:
            for g in [g for g in w if g not in bones]:
                x = w.pop(g)
                if not g.startswith('Soft'):              # the player's soft bones: their share goes back evenly
                    w['Head'] = w.get('Head', 0.0) + x    # anything else she lacks (the ponytail) goes to the Head
        G['set_weights'](o, per)
    for name in skinned:
        o = O[name]
        o.parent = None
        for m in [m for m in o.modifiers if m.type == 'ARMATURE']:
            o.modifiers.remove(m)
        G['bind_to'](o, sk)
    S = B['load']('build_player_soft.py')
    S['SKELETON'] = sk.name
    S['AREAS'] = [a for a in S['AREAS'] if a['name'] == 'SoftArm']
    rep['soft_bones'] = S['soft_bones']()
    BS = B['load']('build_boss1_soft.py')
    BS['MESHES'] = tuple(soft)
    rep['soft'] = BS['paint'](S)
    rep['bones'] = len(sk.data.bones)
    rep['unweighted'] = {m: sum(1 for v in O[m].data.vertices if not v.groups) for m in skinned}
    rep['max_influences'] = max(len(v.groups) for m in skinned for v in O[m].data.vertices)
    return rep
