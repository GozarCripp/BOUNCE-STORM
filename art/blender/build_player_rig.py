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
