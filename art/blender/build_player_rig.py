# Player rig, step 1: Rigify human metarig fitted to the player's joints (from build_player_blockout.py),
# face rig removed (the face is a painted texture), a ponytail chain added, rig generated and the preview
# meshes bound to it. Run inside Blender after build_player_outfit.build():
#   ns = {'__file__': r"...\build_player_rig.py"}; exec(open(ns['__file__']).read(), ns); ns['build']()
import bpy, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else \
    r'C:\Users\david\OneDrive\Desktop\BOUNCESTORM\art\blender'

# T-pose joint positions, left side (+X); right side mirrors. Character faces -Y.
J = {
    'spine': ((0, 0.018, 0.880), (0, 0.010, 0.990)),        # hips
    'spine.001': ((0, 0.010, 0.990), (0, 0.004, 1.090)),
    'spine.002': ((0, 0.004, 1.090), (0, 0.004, 1.180)),
    'spine.003': ((0, 0.004, 1.180), (0, 0.010, 1.280)),     # chest
    'spine.004': ((0, 0.010, 1.280), (0, 0.016, 1.335)),     # neck
    'spine.005': ((0, 0.016, 1.335), (0, 0.018, 1.400)),
    'spine.006': ((0, 0.018, 1.400), (0, 0.018, 1.620)),     # head
    'pelvis.L': ((0, 0.018, 0.880), (0.110, -0.040, 0.960)),
    'thigh.L': ((0.094, 0.012, 0.830), (0.088, -0.010, 0.450)),
    'shin.L': ((0.088, -0.010, 0.450), (0.083, 0.012, 0.075)),
    'foot.L': ((0.083, 0.012, 0.075), (0.085, -0.075, 0.022)),
    'toe.L': ((0.085, -0.075, 0.022), (0.086, -0.128, 0.020)),
    'heel.02.L': ((0.060, 0.045, 0.0), (0.108, 0.045, 0.0)),
    'shoulder.L': ((0.018, -0.010, 1.265), (0.150, 0.010, 1.262)),
    'upper_arm.L': ((0.172, 0.010, 1.252), (0.412, 0.026, 1.250)),
    'forearm.L': ((0.412, 0.026, 1.250), (0.630, 0.010, 1.250)),
    'hand.L': ((0.630, 0.010, 1.250), (0.690, 0.010, 1.250)),
    'breast.L': ((0.058, -0.030, 1.150), (0.058, -0.115, 1.150)),
}
# hand: palms + three-joint fingers across the mitten (real fingers arrive with the game mesh)
for i, (f, y) in enumerate((('f_index', -0.012), ('f_middle', -0.004), ('f_ring', 0.004), ('f_pinky', 0.012)), 1):
    J[f'palm.0{i}.L'] = ((0.640, y, 1.250), (0.700, y, 1.250))
    xs = (0.700, 0.730, 0.758, 0.785) if f != 'f_pinky' else (0.700, 0.722, 0.742, 0.762)
    for k in range(3):
        J[f'{f}.0{k + 1}.L'] = ((xs[k], y, 1.250), (xs[k + 1], y, 1.250))
J['thumb.01.L'] = ((0.650, -0.016, 1.246), (0.676, -0.032, 1.243))
J['thumb.02.L'] = ((0.676, -0.032, 1.243), (0.698, -0.042, 1.241))
J['thumb.03.L'] = ((0.698, -0.042, 1.241), (0.716, -0.048, 1.240))


def fit_fingers_to_game_hand():
    """Rig 4b: palms and fingers follow the game mesh's real hand (FINGERS in build_player_game.py)."""
    G = {'__file__': os.path.join(HERE, 'build_player_game.py')}
    exec(open(G['__file__'], encoding='utf-8').read(), G)
    for i, f in enumerate(('f_index', 'f_middle', 'f_ring', 'f_pinky'), 1):
        pts, _ = G['FINGERS'][f]
        J[f'palm.0{i}.L'] = ((0.640, pts[0][1], 1.250), pts[0])
        for k in range(3):
            J[f'{f}.0{k + 1}.L'] = (pts[k], pts[k + 1])
    pts, _ = G['FINGERS']['thumb']
    for k in range(3):
        J[f'thumb.0{k + 1}.L'] = (pts[k], pts[k + 1])


fit_fingers_to_game_hand()

HEAD_C = Vector((0, 0.005, 1.62 - 0.27 * 0.47))
PONYTAIL = [Vector(p) + HEAD_C for p in ((0, 0.082, 0.112), (0, 0.18, 0.11), (0.004, 0.25, 0.0),
                                         (0.03, 0.272, -0.14), (0.07, 0.255, -0.26), (0.115, 0.205, -0.35))]


def mirror(name):
    return name[:-2] + '.R' if name.endswith('.L') else None


def fit_metarig():
    for o in list(bpy.data.objects):
        if o.name.startswith(('metarig', 'rig', 'WGTS')):
            bpy.data.objects.remove(o, do_unlink=True)
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.armature_human_metarig_add()
    m = bpy.context.object
    m.name = 'metarig'
    bpy.ops.object.mode_set(mode='EDIT')
    eb = m.data.edit_bones
    # drop the face rig
    doomed = []
    stack = [eb['face']]
    while stack:
        b = stack.pop()
        doomed.append(b)
        stack.extend(b.children)
    for b in doomed:
        eb.remove(b)
    for name, (h, t) in J.items():
        for nm, sx in ((name, 1), (mirror(name), -1)):
            if nm is None or nm not in eb:
                continue
            b = eb[nm]
            b.head = (h[0] * sx, h[1], h[2])
            b.tail = (t[0] * sx, t[1], t[2])
    # rolls: arms and hands with local Z up, everything else facing forward
    bpy.ops.armature.select_all(action='DESELECT')
    arm_like = ('shoulder', 'upper_arm', 'forearm', 'hand', 'palm', 'f_', 'thumb')
    for b in eb:
        b.select = b.name.startswith(arm_like)
    bpy.ops.armature.calculate_roll(type='GLOBAL_POS_Z')
    for b in eb:
        b.select = not b.name.startswith(arm_like) and not b.name.startswith('heel')
    bpy.ops.armature.calculate_roll(type='GLOBAL_NEG_Y')
    # ponytail chain off the head
    prev = eb['spine.006']
    for i in range(len(PONYTAIL) - 1):
        b = eb.new(f'ponytail.0{i + 1}')
        b.head, b.tail = PONYTAIL[i], PONYTAIL[i + 1]
        b.parent = prev
        b.use_connect = i > 0
        prev = b
    bpy.ops.object.mode_set(mode='POSE')
    m.pose.bones['ponytail.01'].rigify_type = 'limbs.simple_tentacle'
    bpy.ops.object.mode_set(mode='OBJECT')
    return m


def generate(metarig):
    bpy.ops.object.select_all(action='DESELECT')
    metarig.select_set(True)
    bpy.context.view_layer.objects.active = metarig
    bpy.ops.pose.rigify_generate()
    rig = bpy.context.view_layer.objects.active
    metarig.hide_set(True)
    metarig.hide_render = True
    return rig


def armature_first(ob, rig):
    md = ob.modifiers.get('Armature') or ob.modifiers.new('Armature', 'ARMATURE')
    md.object = rig
    ob.modifiers.move(list(ob.modifiers).index(md), 0)


def bind(rig):
    for o in list(bpy.data.objects):     # turnaround copies share mesh data; drop them
        if o.name.startswith(('PlayerBlockout_Side', 'PlayerBlockout_Back')):
            for c in list(o.children):
                bpy.data.objects.remove(c, do_unlink=True)
            bpy.data.objects.remove(o, do_unlink=True)
    skinned = ['PlayerBlockout_Fused', 'Player_Head', 'Player_Hair', 'Player_Top', 'Player_Shorts']
    rigid = {'Player_Float.L': 'DEF-forearm.L.001', 'Player_Float.R': 'DEF-forearm.R.001',
             'Player_Visor': 'DEF-spine.006', 'Player_Scrunchie': 'DEF-spine.006'}
    report = {}
    for name in skinned:
        ob = bpy.data.objects[name]
        mw = ob.matrix_world.copy()
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        ob.matrix_world = mw
        armature_first(ob, rig)
        report[name] = len(ob.vertex_groups)
    for name, bone in rigid.items():
        ob = bpy.data.objects[name]
        mw = ob.matrix_world.copy()
        ob.parent = rig
        ob.matrix_world = mw
        ob.vertex_groups.clear()
        vg = ob.vertex_groups.new(name=bone)
        vg.add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
        armature_first(ob, rig)
        report[name] = bone
    return report


def build():
    m = fit_metarig()
    rig = generate(m)
    rig.name = 'PlayerRig'
    return {'rig': rig.name, 'bones': len(rig.data.bones),
            'deform': len([b for b in rig.data.bones if b.use_deform]), 'bound': bind(rig)}


# ---------------------------------------------------------------- posing helpers + renders
def fk(rig):
    """Switch arms and legs to FK so poses are set joint by joint."""
    for side in ('L', 'R'):
        for ctl in (f'upper_arm_parent.{side}', f'thigh_parent.{side}'):
            pb = rig.pose.bones.get(ctl)
            if pb and 'IK_FK' in pb:
                pb['IK_FK'] = 1.0


def turn(rig, bone, axis, deg):
    """Rotate a pose bone about a world axis through its head, whatever its rotation mode."""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    M = pb.matrix.copy()
    loc = M.translation.copy()
    R = Matrix.Rotation(math.radians(deg), 4, Vector(axis))
    pb.matrix = Matrix.Translation(loc) @ R @ Matrix.Translation(-loc) @ M
    bpy.context.view_layer.update()


def orbit_sheet(path, views=(0, 90, 180), center=(0, 0, 0.82), dist=6.0, ortho=2.0, size=(620, 820)):
    import numpy as np
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.startswith(('OrbitRig', 'OrbitCam', 'OrbitSun', 'Cam', 'Sun', 'HeroCam', 'HeroSun',
                              'HeadRig', 'HeadCam', 'HeadSun')):
            bpy.data.objects.remove(o, do_unlink=True)
    pivot = bpy.data.objects.new('OrbitRig', None)
    sc.collection.objects.link(pivot)
    pivot.location = center
    cam = bpy.data.objects.new('OrbitCam', bpy.data.cameras.new('OrbitCam'))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', ortho
    cam.parent = pivot
    cam.location, cam.rotation_euler = (0, -dist, 0), (math.radians(90), 0, 0)
    sun = bpy.data.objects.new('OrbitSun', bpy.data.lights.new('OrbitSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle = 4, 0.0
    sun.parent = pivot
    sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = size
    tiles, tmp = [], os.path.join(os.path.dirname(path), '_tile.png')
    for deg in views:
        pivot.rotation_euler = (0, 0, math.radians(deg))
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp, check_existing=False)
        tiles.append(np.array(im.pixels[:], dtype=np.float32).reshape(size[1], size[0], 4))
        bpy.data.images.remove(im)
    os.remove(tmp)
    sheet = np.concatenate(tiles, axis=1)
    out = bpy.data.images.new('orbit_sheet', sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw, out.file_format = path, 'PNG'
    out.save()
    bpy.data.images.remove(out)
    return path


# ================================================================ step 2: clean deform skeleton
# 60 bones named after Unity's HumanBodyBones (auto-maps to a Humanoid avatar), each following a Rigify
# ORG bone (or DEF bone for the forearm twist) with Copy Transforms. Mesh weights move from Rigify's 78
# DEF bones onto these by summing (see `merge`), so the export rig is small and the controls stay Rigify's.
FINGERS = (('Thumb', 'thumb'), ('Index', 'f_index'), ('Middle', 'f_middle'), ('Ring', 'f_ring'),
           ('Little', 'f_pinky'))
JOINTS = ('Proximal', 'Intermediate', 'Distal')


def skeleton_spec():
    """(name, parent, head_from, tail_from, follow, merged DEF groups)"""
    S = []

    def add(name, parent, src, follow=None, tail=None, merge=()):
        S.append((name, parent, src, tail or src, follow or src, list(merge)))

    add('Hips', None, 'ORG-spine', merge=('DEF-spine', 'DEF-pelvis.L', 'DEF-pelvis.R'))
    add('Spine', 'Hips', 'ORG-spine.001', merge=('DEF-spine.001',))
    add('Chest', 'Spine', 'ORG-spine.002', merge=('DEF-spine.002',))
    add('UpperChest', 'Chest', 'ORG-spine.003', merge=('DEF-spine.003',))
    add('Neck', 'UpperChest', 'ORG-spine.004', tail='ORG-spine.005', merge=('DEF-spine.004', 'DEF-spine.005'))
    add('Head', 'Neck', 'ORG-spine.006', merge=('DEF-spine.006',))
    for i in range(1, 5):
        add(f'Ponytail{i}', 'Head' if i == 1 else f'Ponytail{i - 1}', f'ORG-ponytail.0{i}',
            tail='ORG-ponytail.05' if i == 4 else None,
            merge=(f'DEF-ponytail.0{i}',) + (('DEF-ponytail.05',) if i == 4 else ()))
    for s, P in (('L', 'Left'), ('R', 'Right')):
        add(f'{P}Shoulder', 'UpperChest', f'ORG-shoulder.{s}', merge=(f'DEF-shoulder.{s}',))
        add(f'{P}UpperArm', f'{P}Shoulder', f'ORG-upper_arm.{s}',
            merge=(f'DEF-upper_arm.{s}', f'DEF-upper_arm.{s}.001'))
        add(f'{P}LowerArm', f'{P}UpperArm', f'ORG-forearm.{s}', merge=(f'DEF-forearm.{s}',))
        add(f'{P}LowerArmTwist', f'{P}LowerArm', f'DEF-forearm.{s}.001', merge=(f'DEF-forearm.{s}.001',))
        add(f'{P}Hand', f'{P}LowerArm', f'ORG-hand.{s}',
            merge=(f'DEF-hand.{s}',) + tuple(f'DEF-palm.0{k}.{s}' for k in range(1, 5)))
        for F, f in FINGERS:
            for k, jn in enumerate(JOINTS, 1):
                add(f'{P}{F}{jn}', f'{P}Hand' if k == 1 else f'{P}{F}{JOINTS[k - 2]}', f'ORG-{f}.0{k}.{s}',
                    merge=(f'DEF-{f}.0{k}.{s}',))
        add(f'{P}UpperLeg', 'Hips', f'ORG-thigh.{s}', merge=(f'DEF-thigh.{s}', f'DEF-thigh.{s}.001'))
        add(f'{P}LowerLeg', f'{P}UpperLeg', f'ORG-shin.{s}', merge=(f'DEF-shin.{s}', f'DEF-shin.{s}.001'))
        add(f'{P}Foot', f'{P}LowerLeg', f'ORG-foot.{s}', merge=(f'DEF-foot.{s}',))
        add(f'{P}Toes', f'{P}Foot', f'ORG-toe.{s}', merge=(f'DEF-toe.{s}',))
        add(f'{P}Breast', 'Chest', f'ORG-breast.{s}', merge=(f'DEF-breast.{s}',))
    return S


def build_skeleton(rig, name='PlayerSkeleton'):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    spec = skeleton_spec()
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = rig.matrix_world.copy()
    ob.show_in_front = True
    arm.display_type = 'STICK'
    src = rig.data.bones
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    for nm, parent, h, t, _, _ in spec:
        b = eb.new(nm)
        b.head = src[h].head_local
        b.tail = src[t].tail_local
        b.align_roll(src[h].matrix_local.col[2].xyz)
        b.use_deform = True
    for nm, parent, *_ in spec:
        if parent:
            eb[nm].parent = eb[parent]
            eb[nm].use_connect = False
    bpy.ops.object.mode_set(mode='POSE')
    for nm, _, _, _, follow, _ in spec:
        c = ob.pose.bones[nm].constraints.new('COPY_TRANSFORMS')
        c.target, c.subtarget = rig, follow
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob


def remap_weights(skel, meshes):
    """Move each mesh from Rigify DEF groups to skeleton groups (summed), and deform it by the skeleton."""
    to_new = {d: nm for nm, _, _, _, _, merge in skeleton_spec() for d in merge}
    out = {}
    for name in meshes:
        ob = bpy.data.objects[name]
        idx = {g.index: g.name for g in ob.vertex_groups}
        per_vert = []
        for v in ob.data.vertices:
            w = {}
            for g in v.groups:
                n = to_new.get(idx[g.group])
                if n and g.weight > 0:
                    w[n] = w.get(n, 0.0) + g.weight
            per_vert.append(w)
        unmapped = sorted({n for n in idx.values() if n not in to_new})
        ob.vertex_groups.clear()
        groups = {}
        for i, w in enumerate(per_vert):
            for n, x in w.items():
                g = groups.get(n) or groups.setdefault(n, ob.vertex_groups.new(name=n))
                g.add([i], min(x, 1.0), 'REPLACE')
        mw = ob.matrix_world.copy()
        ob.parent = skel
        ob.matrix_world = mw
        for md in ob.modifiers:
            if md.type == 'ARMATURE':
                md.object = skel
        out[name] = {'groups': len(groups), 'unmapped': unmapped}
    return out


MESHES = ['PlayerBlockout_Fused', 'Player_Head', 'Player_Hair', 'Player_Top', 'Player_Shorts',
          'Player_Float.L', 'Player_Float.R', 'Player_Visor', 'Player_Scrunchie']


def build_step2():
    rig = bpy.data.objects['PlayerRig']
    skel = build_skeleton(rig)
    rep = remap_weights(skel, MESHES)
    rep['hair_ponytail_verts'] = fix_hair_weights(skel)   # defined below; runs at call time
    return {'skeleton': skel.name, 'bones': len(skel.data.bones), 'meshes': rep}


def fix_hair_weights(skel=None, hair='Player_Hair', reach=0.08):
    """Ponytail strands blend smoothly along the 4 ponytail bones by how far down the chain they sit;
    everything else in the hair is rigid to the Head (auto heat weights stray on thin strands).
    A clump is taken whole: the hair is separate mesh islands (cap, bangs, locks, three ponytail clumps), and
    an island counts as ponytail when most of it lies along the chain. Deciding vertex by vertex left the
    outer side of the thick clumps (further than `reach` from the chain) pinned to the Head, so a strand stayed
    behind when the tail swung far (found making the app icon, 2026-12-24)."""
    skel = skel or bpy.data.objects['PlayerSkeleton']
    ob = bpy.data.objects[hair]
    bones = skel.data.bones
    pts = [bones['Ponytail1'].head_local] + [bones[f'Ponytail{i}'].tail_local for i in range(1, 5)]
    pts = [skel.matrix_world @ p for p in pts]
    names = ['Head'] + [f'Ponytail{i}' for i in range(1, 5)]
    ob.vertex_groups.clear()
    groups = {n: ob.vertex_groups.new(name=n) for n in names}
    head_y = (skel.matrix_world @ bones['Head'].head_local).y

    def along(p):
        best = None
        for i in range(4):
            a, b = pts[i], pts[i + 1]
            ab = b - a
            t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
            d = (a + ab * t - p).length
            if best is None or d < best[0]:
                best = (d, i + t)
        return best                                   # distance from the chain, place on it (0 tie .. 4 tip)

    verts = ob.data.vertices
    link = {v.index: [] for v in verts}
    for e in ob.data.edges:
        a, b = e.vertices
        link[a].append(b)
        link[b].append(a)
    seen, tail_verts = set(), set()
    for v in verts:
        if v.index in seen:
            continue
        island, stack = [], [v.index]
        seen.add(v.index)
        while stack:
            i = stack.pop()
            island.append(i)
            for j in link[i]:
                if j not in seen:
                    seen.add(j)
                    stack.append(j)
        near = 0
        for i in island:
            p = ob.matrix_world @ verts[i].co
            d, s = along(p)
            near += not (d > reach or p.y < head_y + 0.05 or s < 0.02)
        if near * 2 > len(island):
            tail_verts.update(island)
    n_tail = 0
    for v in verts:
        d, s = along(ob.matrix_world @ v.co)
        if v.index not in tail_verts or s < 0.02:
            groups['Head'].add([v.index], 1.0, 'REPLACE')
            continue
        n_tail += 1
        w = {'Head': max(0.0, 1.0 - s / 0.5) if s < 0.5 else 0.0}
        for k in range(4):
            w[f'Ponytail{k + 1}'] = max(0.0, 1.0 - abs(s - (k + 0.5)))
        tot = sum(w.values())
        for n, x in w.items():
            if x > 0:
                groups[n].add([v.index], x / tot, 'REPLACE')
    return {'ponytail_verts': n_tail, 'total': len(ob.data.vertices)}


def rebuild():
    """Regenerate the whole rig chain after joints change: Rigify rig, preview binding, clean skeleton,
    remapped weights, ponytail hair weights. The preview meshes are unbound first."""
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for name in MESHES:
        ob = bpy.data.objects[name]
        mw = ob.matrix_world.copy()
        ob.parent = None
        ob.matrix_world = mw
        ob.vertex_groups.clear()
        for md in list(ob.modifiers):
            if md.type == 'ARMATURE':
                ob.modifiers.remove(md)
    for o in list(bpy.data.objects):
        if o.name in ('PlayerSkeleton', 'PlayerRig') or o.name.startswith(('metarig', 'WGT-')):
            bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name.startswith('WGTS') and not c.objects:
            bpy.data.collections.remove(c)
    for a in list(bpy.data.armatures):
        if a.users == 0:
            bpy.data.armatures.remove(a)
    r1 = build()
    r2 = build_step2()
    return {'rig': r1['bones'], 'deform': r1['deform'], 'skeleton': r2['bones'], 'hair': r2['meshes'].get('hair_ponytail_verts')}
