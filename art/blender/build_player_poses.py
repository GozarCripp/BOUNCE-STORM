# Player power poses (TODO Rig 3). Poses are built from world-space moves and aims on the Rigify controls,
# so they don't depend on each bone's rotation mode or roll. Legs use IK (feet stay planted), arms FK.
# Run inside Blender with the rigged player.blend open:
#   ns = {'__file__': r"...\build_player_poses.py"}; exec(open(ns['__file__']).read(), ns); ns['render_all']()
# Framing rule (ART_BIBLE): full figure, camera aimed at the head / upper body, never at body parts.
import bpy, math, os
from mathutils import Vector, Matrix

ROOT = r'C:\Users\david\OneDrive\Desktop\BOUNCESTORM'
RENDERS = os.path.join(ROOT, 'art', 'renders')


def rig():
    return bpy.data.objects['PlayerRig']


def upd():
    bpy.context.view_layer.update()


def reset():
    r = rig()
    for pb in r.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.scale = (1, 1, 1)
    for s in ('L', 'R'):
        r.pose.bones[f'upper_arm_parent.{s}']['IK_FK'] = 1.0     # arms FK
        r.pose.bones[f'thigh_parent.{s}']['IK_FK'] = 0.0         # legs IK
    for i in range(2, 6):                                         # ponytail links are posed one by one
        for c in r.pose.bones[f'ponytail.0{i}'].constraints:
            if c.type == 'COPY_ROTATION':
                c.mute = True
    upd()


def _apply(bone, R, pivot=None):
    upd()
    pb = rig().pose.bones[bone]
    M = pb.matrix.copy()
    p = M.translation.copy() if pivot is None else Vector(pivot)
    pb.matrix = Matrix.Translation(p) @ R @ Matrix.Translation(-p) @ M
    upd()


def turn(bone, axis, deg):
    """Rotate about a world axis through the bone's head."""
    _apply(bone, Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized()))


def point(ctrl, measured, direction):
    """Rotate control `ctrl` so that bone `measured` (which it drives) points along a world direction."""
    upd()
    pb = rig().pose.bones[measured]
    cur = (pb.tail - pb.head).normalized()
    want = Vector(direction).normalized()
    ang = cur.angle(want)
    if ang > 1e-4:
        turn(ctrl, cur.cross(want), math.degrees(ang))


def twist(bone, deg):
    """Rotate about the bone's own length."""
    upd()
    pb = rig().pose.bones[bone]
    turn(bone, (pb.tail - pb.head).normalized(), deg)


def aim(bone, target):
    """Swing the bone so its tail points at a world point (shortest rotation)."""
    upd()
    pb = rig().pose.bones[bone]
    q = (pb.tail - pb.head).rotation_difference(Vector(target) - pb.head)
    _apply(bone, q.to_matrix().to_4x4())


def move(bone, delta):
    upd()
    pb = rig().pose.bones[bone]
    M = pb.matrix.copy()
    M.translation += Vector(delta)
    pb.matrix = M
    upd()


def reach(side, target, pole):
    """Place the FK arm's wrist on a world point (clamped to arm length), elbow bending toward `pole`."""
    upd()
    up, fo = rig().pose.bones[f'upper_arm_fk.{side}'], rig().pose.bones[f'forearm_fk.{side}']
    S, T = up.head.copy(), Vector(target)
    a, b = (up.tail - up.head).length, (fo.tail - fo.head).length
    d = min((T - S).length, a + b - 1e-3)
    u = (T - S).normalized()
    x = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(a * a - x * x, 0.0))
    pv = Vector(pole) - S
    pv = (pv - u * pv.dot(u)).normalized()
    aim(f'upper_arm_fk.{side}', S + u * x + pv * h)
    aim(f'forearm_fk.{side}', S + u * d)


def curl(side, fingers, deg):
    """Curl fingers toward the palm (all three joints) about the hand's side axis."""
    upd()
    hand = rig().pose.bones[f'hand_fk.{side}']
    axis = hand.matrix.to_3x3().col[0]
    for f in fingers:
        for k in (1, 2, 3):
            turn(f'{f}.0{k}.{side}', axis, deg)


# ---------------------------------------------------------------- staging
def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def sunburst_world(a, b, rays=14, center=(0.5, 0.55)):
    """World shader: camera rays see a screen-space sunburst; lighting sees a dim neutral fill."""
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('World')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    aspect = sc.render.resolution_y / sc.render.resolution_x
    dx = nt.nodes.new('ShaderNodeMath')
    dx.operation = 'SUBTRACT'
    dx.inputs[1].default_value = center[0]
    dy = nt.nodes.new('ShaderNodeMath')
    dy.operation = 'MULTIPLY_ADD'
    dy.inputs[1].default_value = aspect
    dy.inputs[2].default_value = -center[1] * aspect
    at = nt.nodes.new('ShaderNodeMath')
    at.operation = 'ARCTAN2'
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = rays
    sn = nt.nodes.new('ShaderNodeMath')
    sn.operation = 'SINE'
    gt = nt.nodes.new('ShaderNodeMath')
    gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.0
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = srgb(a)
    mix.inputs['B'].default_value = srgb(b)
    sky = nt.nodes.new('ShaderNodeBackground')
    fill = nt.nodes.new('ShaderNodeBackground')
    fill.inputs[0].default_value = (0.12, 0.12, 0.14, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    pick = nt.nodes.new('ShaderNodeMixShader')
    L(tc.outputs['Window'], sep.inputs[0])
    L(sep.outputs['X'], dx.inputs[0])
    L(sep.outputs['Y'], dy.inputs[0])
    L(dy.outputs[0], at.inputs[0])
    L(dx.outputs[0], at.inputs[1])
    L(at.outputs[0], mul.inputs[0])
    L(mul.outputs[0], sn.inputs[0])
    L(sn.outputs[0], gt.inputs[0])
    L(gt.outputs[0], mix.inputs['Factor'])
    L(mix.outputs['Result'], sky.inputs['Color'])
    L(lp.outputs['Is Camera Ray'], pick.inputs[0])
    L(fill.outputs[0], pick.inputs[1])
    L(sky.outputs[0], pick.inputs[2])
    L(pick.outputs[0], out.inputs['Surface'])


def ground_blob(hexc, shade=0.55):
    """Flat toon contact shadow under the feet so poses read as standing, not floating."""
    for o in list(bpy.data.objects):
        if o.name.startswith('PoseBlob'):
            bpy.data.objects.remove(o, do_unlink=True)
    upd()
    feet = [rig().pose.bones[f'ORG-foot.{s}'].head for s in ('L', 'R')]
    c = (feet[0] + feet[1]) / 2
    span = max((feet[0] - feet[1]).xy.length, 0.2)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type='NGON', location=(c.x, c.y, 0.002))
    blob = bpy.context.object
    blob.name = 'PoseBlob'
    blob.scale = (span * 0.5 + 0.22, span * 0.35 + 0.16, 1)
    m = bpy.data.materials.get('Pose_Blob') or bpy.data.materials.new('Pose_Blob')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    col = srgb(hexc)
    em.inputs['Color'].default_value = (col[0] * shade, col[1] * shade, col[2] * shade, 1)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    blob.data.materials.append(m)
    blob.visible_shadow = False
    return blob


def shoot(path, cam_pos, target, lens=45, roll=0.0, colors=('#2AA7D9', '#46C3EE'), size=(1080, 1440),
          sun_rot=(52, 0, -30)):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.startswith(('PoseCam', 'PoseSun', 'PoseBurst', 'OrbitRig', 'OrbitCam', 'OrbitSun', 'HeroCam',
                              'HeroSun', 'Cam', 'Sun', 'HeadRig', 'HeadCam', 'HeadSun')):
            bpy.data.objects.remove(o, do_unlink=True)
    cam = bpy.data.objects.new('PoseCam', bpy.data.cameras.new('PoseCam'))
    sc.collection.objects.link(cam)
    cam.data.lens = lens
    pos, tgt = Vector(cam_pos), Vector(target)
    cam.location = pos
    q = (tgt - pos).to_track_quat('-Z', 'Y')
    cam.rotation_euler = (q @ Matrix.Rotation(math.radians(roll), 4, 'Z').to_quaternion()).to_euler()
    sun = bpy.data.objects.new('PoseSun', bpy.data.lights.new('PoseSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle = 4, 0.0
    sun.rotation_euler = tuple(math.radians(v) for v in sun_rot)
    sc.camera = cam
    ground_blob(colors[0])
    sc.render.resolution_x, sc.render.resolution_y = size
    sunburst_world(*colors)
    sc.render.filepath = path
    skel = bpy.data.objects.get('PlayerSkeleton')
    if skel:
        skel.hide_render = True
    rig().hide_render = True
    bpy.ops.render.render(write_still=True)
    return path


# ---------------------------------------------------------------- poses
def pose_attitude():
    """A: weight on her right leg, left hand on hip, finger-gun at the camera, chin down, smirk."""
    reset()
    move('torso', (-0.095, 0.0, -0.035))                         # hip thrown out to screen left
    turn('hips', (0, 1, 0), 15)
    turn('hips', (0, 0, 1), -12)
    move('foot_ik.L', (0.06, -0.10, 0.0))
    turn('foot_ik.L', (0, 0, 1), 25)
    turn('chest', (0, 0, 1), 22)
    turn('chest', (0, 1, 0), -14)
    # left: hand on hip, elbow out and back
    aim('upper_arm_fk.L', (0.27, 0.07, 1.04))
    aim('forearm_fk.L', (0.095, 0.0, 0.95))
    aim('hand_fk.L', (0.04, -0.02, 0.91))
    # right: finger-gun straight down the lens
    cam = Vector(SHOTS['attitude'][1]['cam_pos'])
    sh = rig().pose.bones['upper_arm_fk.R'].head.copy()
    d = (cam - sh).normalized()
    side = Vector((-1, 0, 0.25)).normalized()
    aim('upper_arm_fk.R', sh + (d * 0.85 + side * 0.15) * 0.24)
    el = rig().pose.bones['forearm_fk.R'].head.copy()
    aim('forearm_fk.R', el + (cam - el).normalized() * 0.22)
    wr = rig().pose.bones['hand_fk.R'].head.copy()
    aim('hand_fk.R', wr + (cam - wr).normalized() * 0.08)
    curl('R', ('f_middle', 'f_ring', 'f_pinky'), 85)
    turn('thumb.01.R', (0, 0, 1), -20)
    turn('neck', (0, 0, 1), 10)
    turn('head', (0, 0, 1), 12)
    turn('head', (0, 1, 0), 10)
    turn('head', (1, 0, 0), 8)
    pose_ponytail([(-0.1, 1.0, 0.35), (-0.2, 0.7, -0.45), (-0.25, 0.3, -1.0), (-0.2, 0.1, -1.0), (-0.1, 0.0, -1.0)])


def pose_ponytail(dirs, seg=0.11):
    """Lay the ponytail chain along world directions, bone by bone (tail follows tail)."""
    for i, d in enumerate(dirs, 1):
        pb = rig().pose.bones[f'ponytail.0{i}']
        upd()
        aim(f'ponytail.0{i}', pb.head + Vector(d).normalized() * seg)


def pose_landing():
    """B: three-point hero landing: hips dropped onto the back heel, deep lean, right fist planted on the
    ground, left arm thrown up and back, eyes up at the lens, ponytail still flying from the drop."""
    reset()
    move('torso', (0.0, 0.06, -0.50))
    move('foot_ik.L', (0.06, -0.30, 0.0))
    move('foot_ik.R', (-0.04, 0.30, 0.06))
    # kneeling foot: toes tucked under, ball of the foot on the sand, heel up behind
    point('foot_ik.R', 'ORG-foot.R', (0.0, -0.25, -1.0))
    point('toe_ik.R', 'ORG-toe.R', (0.0, -1.0, -0.05))
    upd()
    ball = rig().pose.bones['ORG-toe.R'].head.z
    move('foot_ik.R', (0.0, 0.0, 0.028 - ball))
    turn('torso', (1, 0, 0), 26)
    turn('chest', (1, 0, 0), 6)
    turn('chest', (0, 0, 1), -14)
    reach('R', (-0.30, -0.24, 0.04), pole=(-0.8, 0.3, 0.6))
    aim('hand_fk.R', (-0.31, -0.32, 0.0))
    curl('R', ('f_index', 'f_middle', 'f_ring', 'f_pinky'), 80)
    upd()                                                         # back arm flung up and out toward screen right
    shL = rig().pose.bones['upper_arm_fk.L'].head.copy()
    reach('L', shL + Vector((0.24, -0.30, 0.38)), pole=shL + Vector((0.5, 0.1, 0.0)))
    aim('hand_fk.L', shL + Vector((0.28, -0.36, 0.48)))
    turn('neck', (1, 0, 0), -22)
    turn('head', (1, 0, 0), -28)
    turn('head', (0, 0, 1), -10)
    pose_ponytail([(0.0, 1.0, 0.55), (0.08, 1.0, 0.35), (0.16, 1.0, 0.15), (0.26, 0.9, 0.0), (0.36, 0.8, -0.1)])


def pose_stance():
    """C: the stance. Hips thrown out, chest counter-twisted, crossed leg up on its toes, open hand framing
    the face, other arm a long diagonal, ponytail whipped out wide. Shot low on a dutch angle."""
    reset()
    move('torso', (0.07, 0.02, -0.13))
    turn('hips', (0, 0, 1), -16)
    turn('hips', (0, 1, 0), -10)
    move('foot_ik.R', (0.20, -0.10, 0.24))                       # crossed knee lifted: the hook of the S
    turn('foot_ik.R', (0, 0, 1), -30)
    turn('foot_ik.R', (1, 0, 0), -55)
    move('foot_ik.L', (0.10, 0.08, 0.0))
    turn('foot_ik.L', (0, 0, 1), 25)
    turn('chest', (0, 0, 1), 26)
    turn('chest', (0, 1, 0), 14)
    turn('chest', (1, 0, 0), -8)
    turn('neck', (0, 0, 1), -12)
    turn('head', (0, 0, 1), -16)
    turn('head', (0, 1, 0), -14)
    turn('head', (1, 0, 0), 9)
    # left hand open beside the eye, palm to the lens (placed from where the head ended up)
    upd()
    hb = rig().pose.bones['head'].head.copy()
    reach('L', hb + Vector((0.10, -0.12, 0.08)), pole=(0.7, 0.1, 1.0))
    aim('hand_fk.L', hb + Vector((0.08, -0.16, 0.17)))
    curl('L', ('f_index', 'f_middle', 'f_ring', 'f_pinky'), -10)
    # right arm: long diagonal down and back
    reach('R', (-0.66, 0.16, 0.74), pole=(-0.4, -0.4, 1.4))
    aim('hand_fk.R', (-0.74, 0.18, 0.68))
    curl('R', ('f_index', 'f_middle', 'f_ring', 'f_pinky'), -10)
    pose_ponytail([(0.55, 0.65, 0.55), (0.9, 0.4, 0.3), (1.0, 0.15, 0.1), (1.0, -0.05, -0.1), (0.85, -0.2, -0.3)])


SHOTS = {
    'attitude': (pose_attitude, dict(cam_pos=(-1.05, -3.0, 1.05), target=(0.0, 0.0, 1.0), lens=42,
                                     colors=('#1FA8D8', '#3FC6F0'))),
    'landing': (pose_landing, dict(cam_pos=(-2.05, -1.85, 0.42), target=(0.0, -0.10, 0.66), lens=40,
                                   colors=('#F28A3C', '#FFB85C'))),
    'stance': (pose_stance, dict(cam_pos=(-0.75, -3.0, 0.50), target=(0.05, 0.0, 0.98), lens=44, roll=-13,
                                 colors=('#6A2BC2', '#D63FA8'), sun_rot=(48, 0, 30))),
}


VERSIONS = {'attitude': 2, 'landing': 3, 'stance': 1}   # current approved take of each pose


def render(name, version=None, tag=''):
    version = version or VERSIONS[name]
    fn, kw = SHOTS[name]
    fn()
    return shoot(os.path.join(RENDERS, f'player_pose_{name}{tag}_v{version}.png'), **kw)


def render_all(version=None):
    return [render(n, version) for n in SHOTS]
