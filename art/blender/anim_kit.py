# Animation kit shared by build_player_anims.py and build_boss1_anims.py.
# Clips are made by script on the game skeleton itself (Unity Humanoid bone names), so they can be rebuilt:
#   * Pose: forward kinematics in plain maths (no depsgraph updates): world-space turns and aims on bones,
#     two-bone IK for planted feet, finger curls, and a blend between two poses.
#   * bake(): a clip is a function time -> Pose; every frame is keyed on the skeleton at 30 fps.
#   * export_clip(): one FBX per clip, skeleton only, same axes as the model FBX (Unity copies the model's avatar).
#   * filmstrip(): rows of frames with a name on each row, for David's approval.
# Blender axes: she faces -Y, her left is +X, up is +Z. Bones point along their local +Y.
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

FPS = 30
AXES = {'X': Vector((1, 0, 0)), 'Y': Vector((0, 1, 0)), 'Z': Vector((0, 0, 1))}
SKIP = ('Ponytail', 'TwinTail', 'Cape', 'Tail', 'Breast', 'Twist', 'Soft')     # spring bones and helpers: Unity drives these, never keyed


def _axis(a):
    return AXES[a].copy() if isinstance(a, str) else Vector(a).normalized()


class Rig:
    """Rest data of a skeleton (armature object at the origin)."""

    def __init__(self, sk):
        self.sk = sk
        self.names = [b.name for b in sk.data.bones]              # parents come before children
        self.parent = {b.name: (b.parent.name if b.parent else None) for b in sk.data.bones}
        self.rest = {b.name: b.matrix_local.copy() for b in sk.data.bones}
        self.rel = {n: (self.rest[self.parent[n]].inverted() @ self.rest[n]) if self.parent[n] else self.rest[n].copy()
                    for n in self.names}
        self.keyed = [n for n in self.names if not any(s in n for s in SKIP)]
        self.root = next(n for n in self.names if self.parent[n] is None)

    def pose(self):
        return Pose(self)


class Pose:
    def __init__(self, rig):
        self.rig = rig
        self.q = {n: Quaternion() for n in rig.names}             # bone-local rotations (pose basis)
        self.off = Vector((0, 0, 0))                              # hips offset from rest, world space
        self.feet = {}                                            # side -> dict(pos, yaw, pitch, pole): planted feet
        self._w = None

    def copy(self):
        p = Pose(self.rig)
        p.q = {n: q.copy() for n, q in self.q.items()}
        p.off = self.off.copy()
        p.feet = {s: dict(f) for s, f in self.feet.items()}
        return p

    # ---- forward kinematics
    def world(self, name):
        if self._w is None:
            w, r = {}, self.rig
            for n in r.names:
                m = r.rel[n] @ self.q[n].to_matrix().to_4x4()
                if r.parent[n]:
                    m = w[r.parent[n]] @ m
                else:
                    m = Matrix.Translation(self.off) @ m
                w[n] = m
            self._w = w
        return self._w[name]

    def head(self, name):
        return self.world(name).translation.copy()

    def tail(self, name):
        b = self.rig.sk.data.bones[name]
        return self.world(name) @ Vector((0, b.length, 0))

    def direction(self, name):
        return (self.world(name).to_3x3() @ Vector((0, 1, 0))).normalized()

    def _frame(self, name):
        """Rotation of the frame the bone's own rotation is applied in (parent pose x rest offset)."""
        r = self.rig
        a = r.rel[name].to_3x3()
        if r.parent[name]:
            a = self.world(r.parent[name]).to_3x3() @ a
        return a

    def _rotate(self, name, R):
        """Apply world rotation R (3x3) to a bone about its own head."""
        a = self._frame(name)
        self.q[name] = (a.inverted() @ R @ a).to_quaternion() @ self.q[name]
        self._w = None

    # ---- posing, all in world space
    def turn(self, name, axis, deg):
        self._rotate(name, Matrix.Rotation(math.radians(deg), 3, _axis(axis)))
        return self

    def aim(self, name, d):
        """Swing the bone the shortest way so it points along world direction d."""
        self._rotate(name, self.direction(name).rotation_difference(Vector(d).normalized()).to_matrix())
        return self

    def aim_at(self, name, point):
        return self.aim(name, Vector(point) - self.head(name))

    def twist(self, name, deg):
        return self.turn(name, self.direction(name), deg)

    def set_rot(self, name, R):
        """Set the bone's world rotation to R x its rest rotation."""
        a = self._frame(name)
        self.q[name] = (a.inverted() @ Matrix(R).to_3x3() @ self.rig.rest[name].to_3x3()).to_quaternion()
        self._w = None
        return self

    def move(self, delta):
        self.off += Vector(delta)
        self._w = None
        return self

    def face(self, name, rest_dir, want):
        """Twist the bone about its length until the direction that was `rest_dir` in the rest pose points as
        close to `want` as it can (keeps knees and elbows bending the right way)."""
        ax = self.direction(name)
        cur = self.world(name).to_3x3() @ self.rig.rest[name].to_3x3().inverted() @ Vector(rest_dir)
        cur = cur - ax * cur.dot(ax)
        want = Vector(want) - ax * Vector(want).dot(ax)
        if cur.length < 1e-5 or want.length < 1e-5:
            return self
        ang = cur.angle(want)
        if cur.cross(want).dot(ax) < 0:
            ang = -ang
        self._rotate(name, Matrix.Rotation(ang, 3, ax))
        return self

    def ik(self, upper, lower, target, pole, rest_bend):
        """Two-bone IK: the end of `lower` goes to `target` (clamped to the limb's reach), the middle joint
        bends toward world direction `pole`. rest_bend = the way that joint faces in the rest pose."""
        bones = self.rig.sk.data.bones
        a, b = bones[upper].length, bones[lower].length
        S, T = self.head(upper), Vector(target)
        d = max(min((T - S).length, a + b - 1e-3), abs(a - b) + 1e-3)
        u = (T - S).normalized()
        x = (a * a - b * b + d * d) / (2 * d)
        h = math.sqrt(max(a * a - x * x, 0.0))
        pv = Vector(pole) - u * Vector(pole).dot(u)
        pv = pv.normalized() if pv.length > 1e-5 else Vector((0, -1, 0))
        self.aim_at(upper, S + u * x + pv * h)
        self.face(upper, rest_bend, pv)
        self.aim_at(lower, S + u * d)
        self.face(lower, rest_bend, pv)
        return self

    def plant(self):
        """Solve both legs onto their planted feet (call after anything that moved the hips)."""
        for side, f in self.feet.items():
            yaw = Matrix.Rotation(math.radians(f['yaw']), 3, 'Z')
            toe = yaw @ Vector((0, -1, 0))
            pole = (toe + Vector(f.get('pole', (0, 0, 0)))).normalized()
            self.ik(f'{side}UpperLeg', f'{side}LowerLeg', f['pos'], pole, (0, -1, 0))
            pitch = Matrix.Rotation(math.radians(f.get('pitch', 0.0)), 3, yaw @ Vector((1, 0, 0)))
            self.set_rot(f'{side}Foot', pitch @ yaw)
        return self

    def arm(self, side, upper, fore, hand=None, palm=0.0):
        """Aim an arm by world directions; the elbow is kept bending the natural way."""
        u, f = Vector(upper).normalized(), Vector(fore).normalized()
        self.aim(f'{side}UpperArm', u)
        elbow = -(f - u * f.dot(u))
        if elbow.length > 0.05:
            self.face(f'{side}UpperArm', (0, 1, 0), elbow)
        self.aim(f'{side}LowerArm', f)
        if elbow.length > 0.05:
            self.face(f'{side}LowerArm', (0, 1, 0), elbow)
        self.aim(f'{side}Hand', hand if hand is not None else f)
        if palm:
            self.twist(f'{side}Hand', palm)
        return self

    def curl(self, side, fingers, angles):
        """Bend finger joints about their local X (proximal, intermediate, distal), as build_boss1.curl()."""
        for f in fingers:
            for seg, deg in zip(('Proximal', 'Intermediate', 'Distal'), angles):
                self.q[f'{side}{f}{seg}'] = Quaternion((1, 0, 0), math.radians(deg))
        self._w = None
        return self

    # ---- to Blender
    def apply(self):
        sk, r = self.rig.sk, self.rig
        for n in r.names:
            pb = sk.pose.bones[n]
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = self.q[n]
            pb.location = (0, 0, 0)
            pb.scale = (1, 1, 1)
        sk.pose.bones[r.root].location = r.rest[r.root].to_3x3().inverted() @ self.off


def _slerp(a, b, w):
    """Slerp that also runs past 0..1 (for overshoot)."""
    d = a.inverted() @ b
    if d.w < 0:
        d = -d
    axis, ang = d.to_axis_angle()
    return a @ Quaternion(axis, ang * w) if abs(ang) > 1e-7 else a.copy()


def from_skeleton(rig):
    """Read the pose the skeleton is in right now (for poses made by older scripts, e.g. intro_pose())."""
    bpy.context.view_layer.update()
    p = rig.pose()
    for n in rig.names:
        p.q[n] = rig.sk.pose.bones[n].matrix_basis.to_quaternion()
    return p


def mix(a, b, w):
    """Blend pose a toward pose b (w 0..1, or a little past it); planted feet blend too and the legs are solved again."""
    p = a.copy()
    for n in p.q:
        p.q[n] = _slerp(a.q[n], b.q[n], w)
    p.off = a.off.lerp(b.off, w)
    p.feet = {}
    for s in a.feet:
        if s in b.feet:
            fa, fb = a.feet[s], b.feet[s]
            p.feet[s] = dict(pos=Vector(fa['pos']).lerp(Vector(fb['pos']), w),
                             yaw=fa['yaw'] + (fb['yaw'] - fa['yaw']) * w,
                             pitch=fa.get('pitch', 0.0) + (fb.get('pitch', 0.0) - fa.get('pitch', 0.0)) * w,
                             pole=Vector(fa.get('pole', (0, 0, 0))).lerp(Vector(fb.get('pole', (0, 0, 0))), w))
    p._w = None
    return p.plant()


def ease(t):
    """Smooth 0..1."""
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ramp(t, t0, t1):
    return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def overshoot(t, amount=1.4):
    """0..1 that swings past 1 and settles (for snapping into a power pose)."""
    t = min(max(t, 0.0), 1.0) - 1.0
    return t * t * ((amount + 1) * t + amount) + 1.0


# ---------------------------------------------------------------- baking and export
def bake(rig, name, seconds, fn, loop=False):
    """Key every frame of fn(t seconds) -> Pose into a new action. A loop's last frame equals its first."""
    sk = rig.sk
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    sk.animation_data_create()
    sk.animation_data.action = act
    n = round(seconds * FPS)
    last = {}
    for f in range(n + 1):
        t = (0.0 if loop and f == n else f / FPS)
        p = fn(t)
        for b in rig.keyed:                                       # keep quaternions on one side: no flips
            if b in last and last[b].dot(p.q[b]) < 0:
                p.q[b] = -p.q[b]
            last[b] = p.q[b].copy()
        p.apply()
        for b in rig.keyed:
            sk.pose.bones[b].keyframe_insert('rotation_quaternion', frame=f)
        sk.pose.bones[rig.root].keyframe_insert('location', frame=f)
    act['frames'] = n
    act['loop'] = loop
    return act


def use(rig, act):
    sc = bpy.context.scene
    sc.render.fps = FPS
    rig.sk.animation_data.action = act
    slots = getattr(act, 'slots', None)
    if slots and getattr(rig.sk.animation_data, 'action_slot', None) is None:
        rig.sk.animation_data.action_slot = slots[0]
    sc.frame_start, sc.frame_end = 0, act['frames']


def export_clip(rig, act, path):
    """Skeleton-only FBX holding one clip, exported like the model (see export_player.py)."""
    sk = rig.sk
    use(rig, act)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    parent = sk.parent
    sk.parent = None
    hidden = sk.hide_viewport, sk.hide_get()
    sk.hide_viewport = False
    sk.hide_set(False)
    try:
        bpy.ops.object.select_all(action='DESELECT')
        sk.select_set(True)
        bpy.context.view_layer.objects.active = sk
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={'ARMATURE'},
            apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
            axis_forward='-Z', axis_up='Y', bake_space_transform=False,
            add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
            use_armature_deform_only=True, armature_nodetype='NULL',
            bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False,
            bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1.0,
            bake_anim_simplify_factor=0.0)
    finally:
        sk.parent = parent
        sk.hide_viewport = hidden[0]
        sk.hide_set(hidden[1])
    return path


# ---------------------------------------------------------------- filmstrip
def _load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1].copy()


def _save(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new('strip_out', w, h, alpha=True)
    img.pixels.foreach_set(np.clip(arr[::-1], 0, 1).astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    return path


def _label(text, size, tmp):
    """Render a line of text (Blender's own font) as an image."""
    sc = bpy.data.scenes.new('StripLabel')
    try:
        cu = bpy.data.curves.new('StripLabel', 'FONT')
        cu.body, cu.align_x, cu.align_y, cu.size = text, 'CENTER', 'CENTER', 0.5
        ob = bpy.data.objects.new('StripLabel', cu)
        m = bpy.data.materials.new('StripLabel')
        m.use_nodes = True
        m.node_tree.nodes.clear()
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (1, 1, 1, 1)
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
        cu.materials.append(m)
        cam = bpy.data.objects.new('StripLabelCam', bpy.data.cameras.new('StripLabelCam'))
        cam.data.type, cam.data.ortho_scale = 'ORTHO', 0.5 * size[0] / size[1] * 1.6
        cam.location = (0, 0, 5)
        for o in (ob, cam):
            sc.collection.objects.link(o)
        w = bpy.data.worlds.new('StripLabel')
        w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.014, 0.02, 1)
        sc.world, sc.camera = w, cam
        sc.render.engine = 'BLENDER_EEVEE'
        sc.view_settings.view_transform = 'Standard'
        sc.render.resolution_x, sc.render.resolution_y = size
        sc.render.filepath = os.path.join(tmp, 'label.png')
        bpy.ops.render.render(write_still=True, scene=sc.name)
        return _load(sc.render.filepath)
    finally:
        bpy.data.scenes.remove(sc)


def filmstrip(path, rig, rows, cam_pos, target, lens=50, cell=(330, 420), bg=(0.33, 0.69, 0.86, 1), cols=7):
    """rows = [(label, action)]: `cols` evenly spaced frames of each clip, one clip a row, named above it."""
    sc = bpy.context.scene
    tmp = os.path.join(bpy.app.tempdir, 'bs_strip')
    os.makedirs(tmp, exist_ok=True)
    cam = bpy.data.objects.new('StripCam', bpy.data.cameras.new('StripCam'))
    sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = cam_pos
    cam.rotation_euler = (Vector(target) - Vector(cam_pos)).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('StripSun', bpy.data.lights.new('StripSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.use_shadow = 4, 0.0, False
    sun.rotation_euler = (Vector(target) - Vector(cam_pos) + Vector((0.5, 0, -1.2))).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('StripWorld')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = bg
    old_world, sc.world, sc.camera = sc.world, w, cam
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = cell
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    lab_h = 44
    sheet = np.zeros((len(rows) * (cell[1] + lab_h), cols * cell[0], 4), dtype=np.float32)
    sheet[..., 3] = 1
    try:
        for r, (label, act) in enumerate(rows):
            use(rig, act)
            n = act['frames']
            frames = [round(i * (n - (1 if act['loop'] else 0)) / (cols - 1)) for i in range(cols)]
            y0 = r * (cell[1] + lab_h)
            lab = _label(f'{label}   ({n / FPS:.1f} s{", loop" if act["loop"] else ""})   frames '
                         + ' '.join(str(f) for f in frames), (cols * cell[0], lab_h), tmp)
            sheet[y0:y0 + lab_h] = lab
            for c, f in enumerate(frames):
                sc.frame_set(f)
                sc.render.filepath = os.path.join(tmp, f'cell_{r}_{c}.png')
                bpy.ops.render.render(write_still=True)
                sheet[y0 + lab_h:y0 + lab_h + cell[1], c * cell[0]:(c + 1) * cell[0]] = _load(sc.render.filepath)
    finally:
        sc.world = old_world
        for o in (cam, sun):
            bpy.data.objects.remove(o)
    return _save(sheet, path)
