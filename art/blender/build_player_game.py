"""Rig 4a: the game mesh. Low-poly copies of the preview character in the `Game` collection.

Budget (ART_BIBLE): <= 8k triangles, <= 4 materials, real fingers.
Run inside the open player.blend (the preview meshes, PlayerRig and PlayerSkeleton must exist).
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.join(HERE, '..', 'renders')


def col():
    c = bpy.data.collections.get('Game')
    if c is None:
        c = bpy.data.collections.new('Game')
        bpy.context.scene.collection.children.link(c)
    return c


def rest_mesh(src, skip=('ARMATURE', 'SOLIDIFY')):
    """World-space copy of an object's evaluated mesh, without the armature and the outline/thickness shells."""
    saved = {}
    for md in src.modifiers:
        saved[md.name] = md.show_viewport
        if md.type in skip:
            md.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
    for md in src.modifiers:
        md.show_viewport = saved[md.name]
    me.transform(src.matrix_world)
    return me


def new_obj(name, me):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    ob = bpy.data.objects.new(name, me)
    col().objects.link(ob)
    return ob


def activate(ob):
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ---------------------------------------------------------------- body
def body(target=2400, seed=5):
    me = rest_mesh(bpy.data.objects['PlayerBlockout_Fused'])
    ob = new_obj('Game_Body', me)
    activate(ob)
    bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=True, use_preserve_sharp=False,
                                     use_preserve_boundary=False, smooth_normals=True,
                                     mode='FACES', target_faces=target, seed=seed)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


# ---------------------------------------------------------------- preview
def wire_preview(path, obs, views=(0, 90), size=(900, 1100), ortho=1.9, z=0.82, cx=0.0, elev=0.0):
    """Workbench render with the topology drawn on top, to check loops and density."""
    sc = bpy.context.scene
    hidden = [o for o in sc.objects if not o.hide_render and o not in obs]
    for o in hidden:
        o.hide_render = True
    wires = []
    for o in obs:
        w = o.copy()
        w.data = o.data
        w.name = o.name + '_WIRE'
        col().objects.link(w)
        md = w.modifiers.new('W', 'WIREFRAME')
        md.thickness, md.use_replace = 0.0012, True
        md.material_offset = 0
        w.color = (0.1, 0.06, 0.2, 1)
        wires.append(w)
    cam_data = bpy.data.cameras.new('WireCam')
    cam_data.type, cam_data.ortho_scale = 'ORTHO', ortho
    cam = bpy.data.objects.new('WireCam', cam_data)
    sc.collection.objects.link(cam)
    old_cam, old_engine = sc.camera, sc.render.engine
    sc.camera, sc.render.engine = cam, 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_object_outline = 'STUDIO', 'OBJECT', False
    for o in obs:
        o.color = (0.93, 0.85, 0.78, 1)
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.film_transparent = False
    outs = []
    for a in views:
        r = math.radians(a)
        e = math.radians(elev)
        tgt = Vector((cx, 0, z))
        cam.location = tgt + 3 * Vector((math.sin(r) * math.cos(e), -math.cos(r) * math.cos(e), math.sin(e)))
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        p = path.replace('.png', f'_{a}.png')
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        outs.append(p)
    for w in wires:
        bpy.data.objects.remove(w)
    bpy.data.objects.remove(cam)
    bpy.data.cameras.remove(cam_data)
    sc.camera, sc.render.engine = old_cam, old_engine
    for o in hidden:
        o.hide_render = False
    return outs


# ---------------------------------------------------------------- hands with real fingers
# Left hand in T-pose: palm down, fingers along +x. Shared with the rig (Rig 4b refits the finger bones to these).
# name: (joint points from knuckle to tip, base radius)
FINGERS = {
    'f_index':  ([(0.703, -0.0135, 1.2485), (0.729, -0.0140, 1.2480), (0.749, -0.0142, 1.2475), (0.767, -0.0144, 1.2470)], 0.0068),
    'f_middle': ([(0.706, 0.0010, 1.2485), (0.734, 0.0010, 1.2480), (0.756, 0.0010, 1.2475), (0.776, 0.0010, 1.2470)], 0.0071),
    'f_ring':   ([(0.703, 0.0150, 1.2485), (0.729, 0.0155, 1.2480), (0.750, 0.0158, 1.2475), (0.769, 0.0160, 1.2470)], 0.0066),
    'f_pinky':  ([(0.697, 0.0280, 1.2485), (0.717, 0.0292, 1.2480), (0.733, 0.0300, 1.2475), (0.748, 0.0306, 1.2470)], 0.0057),
    'thumb':    ([(0.648, -0.0160, 1.2440), (0.671, -0.0300, 1.2405), (0.690, -0.0385, 1.2380), (0.706, -0.0435, 1.2360)], 0.0082),
}
# palm cross-sections: (x, width along y, thickness along z, centre y, centre z)
PALM = [(0.618, 0.046, 0.036, 0.0100, 1.2500), (0.640, 0.052, 0.030, 0.0085, 1.2500),
        (0.664, 0.058, 0.026, 0.0075, 1.2495), (0.688, 0.059, 0.023, 0.0075, 1.2492),
        (0.704, 0.055, 0.019, 0.0075, 1.2488)]
WRIST_X = 0.632            # the body's arm is cut here; the palm overlaps it under the wrist float


def _ring(bm, c, d, a, b, n, up=Vector((0, 0, 1)), sq=3.0):
    """Ring of n verts around centre c, perpendicular to direction d; superellipse half-axes a (side) and b (up)."""
    d = d.normalized()
    side = up.cross(d).normalized()
    upv = d.cross(side).normalized()
    out = []
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        cs, sn = math.cos(t), math.sin(t)
        y = a * math.copysign(abs(cs) ** (2 / sq), cs)
        z = b * math.copysign(abs(sn) ** (2 / sq), sn)
        out.append(bm.verts.new(c + side * y + upv * z))
    return out


def _loft(bm, rings, cap_end=None):
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap_end is not None:
        tip = bm.verts.new(cap_end)
        last = rings[-1]
        for i in range(n):
            bm.faces.new((last[i], last[(i + 1) % n], tip))


def hand_bmesh(sx=1):
    bm = bmesh.new()
    m = lambda p: Vector((p[0] * sx, p[1], p[2]))
    # palm: closed at the knuckles, open (and buried in the forearm) at the wrist
    rings = [_ring(bm, m((x, yc, zc)), Vector((sx, 0, 0)), w / 2, t / 2, 8, sq=2.5) for x, w, t, yc, zc in PALM]
    x, w, t, yc, zc = PALM[-1]
    _loft(bm, rings, cap_end=m((x + 0.004, yc, zc)))
    # fingers: 6-sided tubes, one ring per joint, rooted inside the palm, rounded tip
    for name, (pts, r) in FINGERS.items():
        P = [m(p) for p in pts]
        d0 = (P[1] - P[0]).normalized()
        root = P[0] - d0 * (0.020 if name == 'thumb' else 0.010)
        chain = [root] + P[:-1]
        scales = [1.05, 1.0, 0.93, 0.86]
        rs = []
        for k, (c, s) in enumerate(zip(chain, scales)):
            d = (chain[min(k + 1, len(chain) - 1)] - chain[max(k - 1, 0)])
            rs.append(_ring(bm, c, d, r * s, r * s * 0.82, 6))
        dl = (P[-1] - P[-2]).normalized()
        rs.append(_ring(bm, P[-1] - dl * 0.0040, dl, r * 0.80, r * 0.66, 6))
        _loft(bm, rs, cap_end=P[-1] + dl * 0.0022)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    return bm


def hands():
    obs = []
    for sx, s in ((1, 'L'), (-1, 'R')):
        bm = hand_bmesh(sx)
        me = bpy.data.meshes.new(f'Game_Hand.{s}')
        bm.to_mesh(me)
        bm.free()
        obs.append(new_obj(f'Game_Hand.{s}', me))
    return obs


def cut_wrists(ob, x=WRIST_X):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for sx in (1, -1):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(x * sx, 0, 0), plane_no=(sx, 0, 0), dist=1e-5, clear_outer=True)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


# ---------------------------------------------------------------- head, hair, accessories at game density
def head_ns():
    ns = {'__file__': os.path.join(HERE, 'build_player_head.py')}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


def head(u=24, v=16):
    """Same anime head shape and front-projected face UVs as the preview, on a coarse sphere."""
    H = head_ns()
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    for vt in bm.verts:
        vt.co = H['head_point'](vt.co.normalized()) + H['CENTER']
    uv = bm.loops.layers.uv.new('UVMap')
    C, FX, FZ = H['CENTER'], H['FX'], H['FZ']
    for f in bm.faces:
        f.smooth = True
        for lp in f.loops:
            co = lp.vert.co - C
            lp[uv].uv = ((co.x + FX) / (2 * FX), (co.z + FZ) / (2 * FZ))
    me = bpy.data.meshes.new('Game_Head')
    bm.to_mesh(me)
    bm.free()
    return new_obj('Game_Head', me)


def hair(res_div=3, bevel_res=1, cap=(24, 7)):
    """Scalp cap (one-sided; the game shader draws it double-sided) + strands with fewer rings and sides."""
    H = head_ns()
    orig = H['strand']
    H['strand'] = lambda pts, rad, res=6, bevel_res_=2: orig(pts, rad, res=max(2, res // res_div), bevel_res=bevel_res)
    bm = H['build_cap'](n_around=cap[0], n_rows=cap[1])
    strands, tie = H['build_strands']()
    me = bpy.data.meshes.new('Game_Hair')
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
    me.transform(Matrix.Translation(H['CENTER']))
    for p in me.polygons:
        p.use_smooth = True
    return new_obj('Game_Hair', me)


def accessory(src_name, name, decimate=None):
    """Copy of a preview accessory (visor, floats, scrunchie) without its outline shell; optionally decimated."""
    me = rest_mesh(bpy.data.objects[src_name], skip=('ARMATURE',))      # keep the visor's own thickness
    src = bpy.data.objects[src_name]
    # drop the outline shell faces (they use the last material slot)
    out_idx = len(src.material_slots) - 1
    bm = bmesh.new()
    bm.from_mesh(me)
    if src.material_slots[out_idx].material and src.material_slots[out_idx].material.name.startswith('PREVIEW_Outline'):
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index >= out_idx], context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    ob = new_obj(name, me)
    if decimate:
        md = ob.modifiers.new('Dec', 'DECIMATE')
        md.ratio = decimate
        activate(ob)
        bpy.ops.object.modifier_apply(modifier='Dec')
    return ob


def floats(n=18, m=6):
    """Wrist floats rebuilt with fewer segments (3 per puff lobe), same size and place as the preview."""
    O = {'__file__': os.path.join(HERE, 'build_player_outfit.py')}
    exec(open(O['__file__'], encoding='utf-8').read(), O)
    obs = []
    for s, side in ((1, 'L'), (-1, 'R')):
        me = O['puffy_ring'](f'Game_Float.{side}', 0.044, 0.021, n=n, m=m)
        me.transform(Matrix.Translation((0.585 * s, 0.010, 1.250)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
        obs.append(new_obj(f'Game_Float.{side}', me))
    return obs


def accessories():
    return [accessory('Player_Visor', 'Game_Visor', decimate=0.5),
            accessory('Player_Scrunchie', 'Game_Scrunchie', decimate=0.55)] + floats()


# ---------------------------------------------------------------- outfit on the low body, hidden skin removed
def outfit(body):
    O = {'__file__': os.path.join(HERE, 'build_player_outfit.py')}
    exec(open(O['__file__'], encoding='utf-8').read(), O)
    mats = [bpy.data.materials['Player_Cloth'], bpy.data.materials['Player_Navy']]
    obs = []
    for fn, name in ((O['crop_top'], 'Game_Top'), (O['shorts'], 'Game_Shorts')):
        g = fn(body, mats)
        for md in list(g.modifiers):          # no shells in the game mesh: one-sided cloth, outlines by shader
            g.modifiers.remove(md)
        me = g.data
        me.name = name
        bpy.data.objects.remove(g)
        obs.append(new_obj(name, me))
    return obs


def drop_hidden_skin(body, garments, reach=0.02):
    """Delete body faces whose every vertex sits under a garment (a ray out along its normal hits the cloth)."""
    from mathutils.bvhtree import BVHTree
    trees = []
    for g in garments:
        bm = bmesh.new()
        bm.from_mesh(g.data)
        bm.transform(g.matrix_world)
        trees.append(BVHTree.FromBMesh(bm))
        bm.free()
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.normal_update()
    covered = set()
    for v in bm.verts:
        for t in trees:
            hit = t.ray_cast(v.co, v.normal, reach)
            if hit[0] is not None:
                covered.add(v.index)
                break
    doomed = [f for f in bm.faces if all(v.index in covered for v in f.verts)]
    bmesh.ops.delete(bm, geom=doomed, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(body.data)
    bm.free()
    return len(doomed)


# ---------------------------------------------------------------- 3 materials: skin (+face), hair, outfit atlas
TEX = os.path.join(HERE, '..', 'textures')
SKIN, HAIR, WHITE, AQUA, NAVY = '#F4D2B8', '#F2C25C', '#F7F8FC', '#1FD6F0', '#1E2A5C'
NAVY_UV, AQUA_UV = (0.875, 0.25), (0.875, 0.75)        # solid patches on the right quarter of the outfit atlas
SKIN_UV = (0.01, 0.01)                                  # a plain-skin corner of the skin atlas


def pick_ns():
    ns = {'__file__': os.path.join(HERE, 'build_pickups.py')}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


def toon(name, hex_=None, image=None):
    """Blender preview of the game look: flat or textured base colour times a 2-step toon ramp."""
    P = pick_ns()
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    sh = P['SHADOW']
    e = ramp.color_ramp.elements
    e[0].color = tuple(0.45 + 0.55 * sh[i] for i in range(3)) + (1,)
    e[1].position, e[1].color = 0.3, (1, 1, 1, 1)
    mul = nt.nodes.new('ShaderNodeMix')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    em = nt.nodes.new('ShaderNodeEmission')
    if image is not None:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = image
        L(tex.outputs['Color'], mul.inputs['A'])
    else:
        mul.inputs['A'].default_value = P['srgb'](hex_)
    L(dif.outputs[0], s2r.inputs[0])
    L(s2r.outputs['Color'], ramp.inputs['Fac'])
    L(ramp.outputs['Color'], mul.inputs['B'])
    L(mul.outputs['Result'], em.inputs['Color'])
    L(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = P['srgb'](hex_ or SKIN)
    return m


def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.material_index = 0


def flat_uv(ob, uv):
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    for d in me.uv_layers.active.data:
        d.uv = uv


def save_image(img, path):
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()


def to_srgb(c):
    import numpy as np
    c = np.array(c, dtype=float)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def skin_atlas():
    """Face painting (alpha) composited over flat skin: one texture for the whole skin material."""
    import numpy as np
    P = pick_ns()
    face = bpy.data.images.load(os.path.join(TEX, 'player_face.png'), check_existing=True)
    w, h = face.size
    px = np.array(face.pixels[:]).reshape(h, w, 4)
    skin = to_srgb(P['srgb'](SKIN)[:3])                 # PNG pixels are sRGB display values
    a = px[..., 3:4]
    rgb = px[..., :3] * a + skin * (1 - a)
    out = bpy.data.images.get('player_skin_atlas') or bpy.data.images.new('player_skin_atlas', w, h)
    out.scale(w, h)
    out.pixels[:] = np.concatenate([rgb, np.ones_like(a)], axis=2).ravel()
    save_image(out, os.path.join(TEX, 'player_skin_atlas.png'))
    return out


def outfit_atlas(outfit, accessories, size=1024):
    """UV the cloth into the left 3/4, bake the object-space dots into it, paint the navy/aqua patches."""
    import numpy as np
    P = pick_ns()
    me = outfit.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    activate(outfit)
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(me)
    for f in bm.faces:
        f.select = f.material_index == 0
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.01, scale_to_bounds=True)
    bm = bmesh.from_edit_mesh(me)
    uvl = bm.loops.layers.uv.active
    for f in bm.faces:
        for lp in f.loops:
            if f.material_index == 0:
                lp[uvl].uv = (lp[uvl].uv.x * 0.74, lp[uvl].uv.y)
            else:
                lp[uvl].uv = NAVY_UV
    bmesh.update_edit_mesh(me)
    bpy.ops.object.mode_set(mode='OBJECT')
    for a in accessories:
        flat_uv(a, AQUA_UV)
    # bake: object-space voronoi dots, exactly as the preview cloth (identity transform, world == object space)
    img = bpy.data.images.get('player_outfit_atlas') or bpy.data.images.new('player_outfit_atlas', size, size)
    img.scale(size, size)
    bake = bpy.data.materials.new('BAKE_dots')
    bake.use_nodes = True
    nt = bake.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.voronoi_dimensions = '3D'
    vor.inputs['Scale'].default_value = 26.0
    vor.inputs['Randomness'].default_value = 0.0
    lt = nt.nodes.new('ShaderNodeMath')
    lt.operation = 'LESS_THAN'
    lt.inputs[1].default_value = 0.24
    pick = nt.nodes.new('ShaderNodeMix')
    pick.data_type = 'RGBA'
    pick.inputs['A'].default_value = P['srgb'](WHITE)
    pick.inputs['B'].default_value = P['srgb'](AQUA)
    em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.nodes.active = tex
    L(tc.outputs['Object'], vor.inputs['Vector'])
    L(vor.outputs['Distance'], lt.inputs[0])
    L(lt.outputs[0], pick.inputs['Factor'])
    L(pick.outputs['Result'], em.inputs['Color'])
    L(em.outputs[0], out.inputs['Surface'])
    saved = [s.material for s in outfit.material_slots]
    for i in range(len(outfit.material_slots)):
        outfit.material_slots[i].material = bake
    sc = bpy.context.scene
    old_engine = sc.render.engine
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 4
    activate(outfit)
    bpy.ops.object.bake(type='EMIT', margin=6, use_clear=True)
    sc.render.engine = old_engine
    for i, m in enumerate(saved):
        outfit.material_slots[i].material = m
    bpy.data.materials.remove(bake)
    # solid patches (byte images hold sRGB display values)
    px = np.array(img.pixels[:]).reshape(size, size, 4)
    q = int(size * 0.75)
    px[: size // 2, q:, :3] = to_srgb(P['srgb'](NAVY)[:3])
    px[size // 2:, q:, :3] = to_srgb(P['srgb'](AQUA)[:3])
    px[..., 3] = 1.0
    img.pixels[:] = px.ravel()
    save_image(img, os.path.join(TEX, 'player_outfit_atlas.png'))
    return img


# ---------------------------------------------------------------- toon turnaround of the game mesh
def turnaround(path, views=(0, 35, 180), size=(600, 1100)):
    """Toon renders of the game mesh beside each other; preview meshes and rigs hidden, outline shells added
    only for the render (the game draws outlines in its shader)."""
    PZ = {'__file__': os.path.join(HERE, 'build_player_poses.py')}
    exec(open(PZ['__file__'], encoding='utf-8').read(), PZ)
    P = pick_ns()
    sc = bpy.context.scene
    game = list(col().objects)
    hidden = [o for o in sc.objects if not o.hide_render and o not in game and not o.name.startswith('Pose')]
    for o in hidden:
        o.hide_render = True
    om = P['outline_mat']() if 'outline_mat' in P else bpy.data.materials['PREVIEW_Outline']
    for o in game:
        if o.type != 'MESH':
            continue
        o.data.materials.append(om)
        md = o.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
        md.thickness, md.offset, md.use_flip_normals, md.material_offset = 0.004, 1, True, 10
    PZ['sunburst_world']('#1FD6F0', '#5FE3F5')
    shots = []
    for a in views:
        r = math.radians(a)
        p = path.replace('.png', f'_{a}.png')
        PZ['shoot'](p, cam_pos=(3.4 * math.sin(r), -3.4 * math.cos(r), 1.0), target=(0, 0, 0.84), lens=50,
                     roll=0, colors=('#1FD6F0', '#5FE3F5'), size=size)
        shots.append(p)
    for o in game:
        if o.type != 'MESH':
            continue
        o.modifiers.remove(o.modifiers['PREVIEW_Outline'])
        o.data.materials.pop()
    for o in hidden:
        o.hide_render = False
    # side by side
    imgs = [bpy.data.images.load(p) for p in shots]
    import numpy as np
    w, h = size
    sheet = np.concatenate([np.array(i.pixels[:]).reshape(h, w, 4) for i in imgs], axis=1)
    out = bpy.data.images.new('game_sheet', w * len(imgs), h)
    out.pixels[:] = sheet.ravel()
    save_image(out, path)
    for i in imgs:
        bpy.data.images.remove(i)
    bpy.data.images.remove(out)
    for p in shots:
        os.remove(p)
    return path


def tuck_skin(body, cloth, gap=0.004, near=0.05, hem=0.012):
    """Push body vertices that poke through the cloth back under it (away from hems, where skin must show)."""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import intersect_point_line
    bm = bmesh.new()
    bm.from_mesh(cloth.data)
    tree = BVHTree.FromBMesh(bm)
    edges = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in bm.edges if e.is_boundary]
    bm.free()

    def hem_dist(p):
        best = 1e9
        for a, b in edges:
            q, t = intersect_point_line(p, a, b)
            q = a if t < 0 else b if t > 1 else q
            best = min(best, (p - q).length)
        return best

    moved = 0
    for v in body.data.vertices:
        loc, nor, _, d = tree.find_nearest(v.co)
        if loc is None or d > near:
            continue
        if (v.co - loc).dot(nor) > -gap and hem_dist(loc) > hem:
            v.co = loc - nor * gap
            moved += 1
    body.data.update()
    return moved


def drop_head_under_cap(hd, cap=(24, 7)):
    H = head_ns()
    bm = H['build_cap'](n_around=cap[0], n_rows=cap[1])
    me = bpy.data.meshes.new('capcover')
    bm.to_mesh(me)
    bm.free()
    me.transform(Matrix.Translation(H['CENTER']))
    cover = new_obj('Game_CapCover', me)
    n = drop_hidden_skin(hd, [cover], reach=0.04)
    bpy.data.objects.remove(cover)
    bpy.data.meshes.remove(me)
    return n


# ---------------------------------------------------------------- the whole game mesh
def build():
    for o in list(col().objects):
        bpy.data.objects.remove(o)
    b = body()
    cut_wrists(b)
    hl, hr_ = hands()
    hd = head()
    hr = hair()
    acc = accessories()
    top, sho = outfit(b)
    activate(top)
    sho.select_set(True)
    bpy.ops.object.join()
    top.name = top.data.name = 'Game_Outfit'
    drop_hidden_skin(b, [top])
    drop_head_under_cap(hd)
    tuck_skin(b, top)
    tuck_skin(b, top)
    out_img = outfit_atlas(top, acc)
    m_skin = toon('Game_Skin', image=skin_atlas())
    m_hair = toon('Game_Hair', hex_=HAIR)
    m_out = toon('Game_Outfit', image=out_img)
    for o in (b, hl, hr_):
        set_mat(o, m_skin)
        flat_uv(o, SKIN_UV)
    set_mat(hd, m_skin)
    set_mat(hr, m_hair)
    for o in [top] + acc:
        set_mat(o, m_out)
    obs = list(col().objects)
    mats = sorted({s.material.name for o in obs for s in o.material_slots})
    return {'tris': {o.name: tris(o) for o in obs}, 'total': sum(tris(o) for o in obs), 'materials': mats}


# ---------------------------------------------------------------- Rig 4b: skin the game mesh to PlayerSkeleton
MAX_INFLUENCES = 4                                       # Unity's default skin weights setting


def set_weights(ob, per_vert, limit=MAX_INFLUENCES):
    """per_vert: list of {group: weight}. Keeps the strongest `limit`, normalises, writes vertex groups."""
    ob.vertex_groups.clear()
    groups = {}
    for i, w in enumerate(per_vert):
        top = sorted(w.items(), key=lambda kv: -kv[1])[:limit]
        tot = sum(x for _, x in top) or 1.0
        for n, x in top:
            if x / tot > 1e-4:
                g = groups.get(n) or groups.setdefault(n, ob.vertex_groups.new(name=n))
                g.add([i], x / tot, 'REPLACE')
    return len(groups)


def read_weights(ob):
    idx = {g.index: g.name for g in ob.vertex_groups}
    return [{idx[g.group]: g.weight for g in v.groups if g.weight > 0} for v in ob.data.vertices]


def transfer_weights(src, dst, skip=('ARMATURE', 'SOLIDIFY', 'SUBSURF')):
    """Interpolate src's skeleton weights onto dst at the nearest point of src's rest surface."""
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    me = rest_mesh(src, skip=skip)
    assert len(me.vertices) == len(src.data.vertices), 'modifiers changed the topology'
    srcw = read_weights(src)
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
    polys = [list(p.vertices) for p in me.polygons]
    cos = [v.co.copy() for v in me.vertices]
    bpy.data.meshes.remove(me)
    out = []
    for v in dst.data.vertices:
        p = dst.matrix_world @ v.co
        loc, _, fi, _ = tree.find_nearest(p)
        vids = polys[fi]
        bary = poly_3d_calc([cos[k] for k in vids], loc)
        w = {}
        for k, b in zip(vids, bary):
            for n, x in srcw[k].items():
                w[n] = w.get(n, 0.0) + x * b
        out.append(w)
    return set_weights(dst, out)


def rigid_weights(ob, bone):
    return set_weights(ob, [{bone: 1.0}] * len(ob.data.vertices))


def auto_weights(ob, skel):
    """Heat weights from the skeleton (used for the hands, an isolated mesh with clean finger tubes)."""
    ob.vertex_groups.clear()
    activate(skel)
    ob.select_set(True)
    skel.select_set(True)
    bpy.context.view_layer.objects.active = skel
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    w = read_weights(ob)
    return set_weights(ob, w)


def bind_to(ob, skel):
    mw = ob.matrix_world.copy()
    ob.parent = skel
    ob.matrix_world = mw
    md = ob.modifiers.get('Armature') or ob.modifiers.new('Armature', 'ARMATURE')
    md.object = skel
    ob.modifiers.move(list(ob.modifiers).index(md), 0)


def skin():
    skel = bpy.data.objects['PlayerSkeleton']
    O = bpy.data.objects
    R = {'__file__': os.path.join(HERE, 'build_player_rig.py')}
    exec(open(R['__file__'], encoding='utf-8').read(), R)
    rep = {}
    for dst, src in (('Game_Body', 'PlayerBlockout_Fused'), ('Game_Outfit', 'PlayerBlockout_Fused'),
                     ('Game_Head', 'Player_Head'), ('Game_Float.L', 'Player_Float.L'),
                     ('Game_Float.R', 'Player_Float.R')):
        rep[dst] = transfer_weights(O[src], O[dst])
    for side in ('L', 'R'):
        rep[f'Game_Hand.{side}'] = auto_weights(O[f'Game_Hand.{side}'], skel)
    R['fix_hair_weights'](skel, hair='Game_Hair')
    rep['Game_Hair'] = len(O['Game_Hair'].vertex_groups)
    for n in ('Game_Visor', 'Game_Scrunchie'):
        rep[n] = rigid_weights(O[n], 'Head')
    for o in col().objects:
        bind_to(o, skel)
    # every vertex weighted?
    rep['unweighted'] = {o.name: sum(1 for v in o.data.vertices if not v.groups) for o in col().objects}
    return rep


PREVIEW = ['PlayerBlockout_Fused', 'Player_Head', 'Player_Hair', 'Player_Top', 'Player_Shorts',
           'Player_Float.L', 'Player_Float.R', 'Player_Visor', 'Player_Scrunchie']


def show_game(on=True, outline=0.004):
    """Render the game mesh (with render-only outline shells) instead of the preview mesh, or switch back."""
    P = pick_ns()
    om = bpy.data.materials.get('PREVIEW_Outline') or P['outline_mat']()
    for n in PREVIEW:
        bpy.data.objects[n].hide_render = on
    for o in col().objects:
        md = o.modifiers.get('PREVIEW_Outline')
        if on and md is None:
            o.data.materials.append(om)
            md = o.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
            md.thickness, md.offset, md.use_flip_normals, md.material_offset = outline, 1, True, 10
        elif not on and md is not None:
            o.modifiers.remove(md)
            o.data.materials.pop()
        o.hide_render = not on


def render_poses(version=1):
    PZ = {'__file__': os.path.join(HERE, 'build_player_poses.py')}
    exec(open(PZ['__file__'], encoding='utf-8').read(), PZ)
    show_game(True)
    try:
        out = [PZ['render'](n, version=version, tag='_game') for n in PZ['SHOTS']]
    finally:
        show_game(False)
        PZ['reset']()
    return out
