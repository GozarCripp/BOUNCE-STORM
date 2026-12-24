# Player animation clips (TODO Phase 4, "Character animation"): made by script on PlayerSkeleton, exported as
# one skeleton-only FBX a clip for Unity's Humanoid rig, with a filmstrip for David.
#   unity/Assets/_Game/Art/Characters/Player/Animations/Player@Idle.fbx       loop, 2 s: surf stance, bobbing
#   .../Player@LeanLeft.fbx, Player@LeanRight.fbx   loops, 2 s, same bob as Idle so the three blend by movement
#   .../Player@Hit.fbx                              0.5 s flinch, starts and ends on Idle's first frame
#   .../Player@Defeat.fbx                           1.4 s, knocked off the board; holds its last frame
#   art/renders/player_anims_v<N>.png               filmstrip
# Left and right are HER left and right (her left is +X in Blender). She rides regular: left foot forward,
# chest turned to her right, eyes ahead. Leaning left is the heel-side lean, leaning right the toe-side one.
# Ponytail and chest are not keyed: the spring bones move them in Unity.
# Run without the Blender window (nothing is saved to player.blend):
#   blender --background art/blender/player.blend --python art/blender/build_player_anims.py
# or through the MCP add-on with player.blend open (this cuts PlayerSkeleton loose from the Rigify rig, so
# don't save the file afterwards):
#   ns = {'__file__': r"...\build_player_anims.py"}; exec(open(ns['__file__']).read(), ns); ns['build']()
import bpy, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Characters', 'Player', 'Animations')
RENDERS = os.path.join(ROOT, 'art', 'renders')
VERSION = 1


def load(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


K = load('anim_kit.py')
mix, ramp = K['mix'], K['ramp']
BOB = 2.0                                # seconds: one bob of the board; Idle and both leans share it


def skeleton():
    sk = bpy.data.objects['PlayerSkeleton']
    for b in sk.pose.bones:                                       # in memory only: cut the Rigify drive
        for c in list(b.constraints):
            b.constraints.remove(c)
    return K['Rig'](sk)


# ---------------------------------------------------------------- the surf stance and its variations
IDLE = dict(
    hips=(0.0, 0.0, -0.13),              # crouch
    yaw=-55.0,                           # hips turned to her right
    roll=0.0,                            # whole body leaning to her left (+) or right (-)
    bow=8.0,                             # torso tipped toward her chest side
    spine_yaw=18.0, spine_bow=6.0,       # chest turning back toward the nose of the board
    head=(37.0, -4.0, 0.0),              # yaw (to face ahead), pitch (+ = chin down), roll
    foot_l=((0.04, -0.23, 0.075), -33.0, 0.0),                    # ankle, toe yaw, toe pitch
    foot_r=((-0.04, 0.25, 0.075), -78.0, 0.0),
    arm_l=((0.35, -0.60, -0.70), (-0.10, -0.85, -0.45)),          # upper arm, forearm (world directions)
    arm_r=((-0.25, 0.70, -0.65), (-0.55, 0.60, -0.20)),
    fingers=18.0,
)


def vary(base, **kw):
    p = dict(base)
    p.update(kw)
    return p


LEAN_L = vary(IDLE, hips=(0.10, 0.0, -0.17), roll=17.0, bow=10.0, head=(37.0, -2.0, -9.0),
              arm_l=((0.10, -0.70, -0.35), (-0.45, -0.75, -0.05)),
              arm_r=((-0.45, 0.55, -0.50), (-0.80, 0.30, 0.05)))
LEAN_R = vary(IDLE, hips=(-0.09, 0.0, -0.16), roll=-17.0, bow=14.0, head=(37.0, -8.0, 9.0),
              arm_l=((0.25, -0.65, -0.75), (0.0, -0.80, -0.60)),
              arm_r=((-0.05, 0.75, -0.20), (-0.15, 0.70, 0.45)))
FLINCH = vary(IDLE, hips=(0.03, 0.07, -0.09), bow=-12.0, spine_bow=-14.0, head=(30.0, -16.0, 6.0),
              arm_l=((0.60, -0.30, 0.30), (0.30, -0.50, 0.75)),
              arm_r=((-0.50, 0.60, 0.25), (-0.60, 0.40, 0.75)), fingers=-6.0)
RECOIL = vary(FLINCH, hips=(0.05, 0.12, -0.04), bow=-22.0, spine_bow=-24.0, head=(24.0, -26.0, 8.0))
TUMBLE = vary(IDLE, hips=(0.10, 0.22, 0.10), yaw=-75.0, bow=-48.0, spine_bow=-18.0, head=(20.0, -20.0, 0.0),
              foot_l=((0.10, -0.22, 0.40), -40.0, 35.0), foot_r=((-0.16, 0.22, 0.24), -80.0, 30.0),
              arm_l=((0.55, -0.45, 0.55), (0.20, -0.55, 0.80)),
              arm_r=((-0.75, 0.25, 0.45), (-0.55, 0.10, 0.85)), fingers=-6.0)
FALLEN = vary(IDLE, hips=(0.16, 0.34, -0.10), yaw=-95.0, bow=-82.0, spine_bow=-10.0, head=(10.0, -14.0, 0.0),
              foot_l=((0.02, -0.16, 0.62), -60.0, 45.0), foot_r=((-0.28, 0.10, 0.50), -95.0, 40.0),
              arm_l=((0.30, -0.60, 0.70), (0.05, -0.45, 0.90)),
              arm_r=((-0.80, -0.10, 0.55), (-0.60, -0.25, 0.80)), fingers=8.0)


def stance(rig, p, phase=None):
    """Build the pose for a parameter set; `phase` (radians) adds the board's bob."""
    hips, roll, bow, sbow = Vector(p['hips']), p['roll'], p['bow'], p['spine_bow']
    arms = {'Left': [Vector(v) for v in p['arm_l']], 'Right': [Vector(v) for v in p['arm_r']]}
    hy, hp, hr = p['head']
    if phase is not None:
        s, c = math.sin(phase), math.sin(phase - 0.9)             # c trails s: arms and head settle late
        hips = hips + Vector((0, 0, 0.025 * s))
        roll += 1.2 * c
        sbow += 1.5 * s
        hp += 2.0 * c
        for side, sign in (('Left', 1), ('Right', -1)):
            arms[side][0] += Vector((0, 0, 0.07 * c))
            arms[side][1] += Vector((0, 0, 0.10 * c * sign))
    po = rig.pose()
    po.move(hips)
    yaw = Matrix.Rotation(math.radians(p['yaw']), 3, 'Z')
    side_axis = yaw @ Vector((1, 0, 0))                           # her left
    po.turn('Hips', 'Z', p['yaw'])
    po.turn('Hips', side_axis, bow)
    po.turn('Hips', 'Y', roll)
    for b in ('Spine', 'Chest', 'UpperChest'):
        po.turn(b, 'Z', p['spine_yaw'] / 3)
        po.turn(b, po.world(b).to_3x3() @ rig.rest[b].to_3x3().inverted() @ Vector((1, 0, 0)), sbow / 3)
    po.turn('Neck', 'Z', hy * 0.4)
    po.turn('Head', 'Z', hy * 0.6)
    lat = po.world('Head').to_3x3() @ rig.rest['Head'].to_3x3().inverted() @ Vector((1, 0, 0))
    po.turn('Head', lat, hp)
    po.turn('Head', (0, -1, 0), hr)
    for side in ('Left', 'Right'):
        po.arm(side, *arms[side])
        po.curl(side, ('Index', 'Middle', 'Ring', 'Little'), (p['fingers'], p['fingers'] * 1.2, p['fingers'] * 0.8))
    for side, key in (('Left', 'foot_l'), ('Right', 'foot_r')):
        pos, fyaw, pitch = p[key]
        po.feet[side] = dict(pos=Vector(pos), yaw=fyaw, pitch=pitch)
    return po.plant()


# ---------------------------------------------------------------- clips
def clips(rig):
    w = 2 * math.pi / BOB
    idle0 = stance(rig, IDLE, 0.0)
    flinch, recoil = stance(rig, FLINCH), stance(rig, RECOIL)
    tumble, fallen = stance(rig, TUMBLE), stance(rig, FALLEN)

    def hit(t):
        return mix(idle0, flinch, ramp(t, 0.0, 0.07) * (1 - ramp(t, 0.14, 0.5)))

    def defeat(t):
        if t < 0.14:
            return mix(idle0, recoil, ramp(t, 0.0, 0.14))
        if t < 0.65:
            return mix(recoil, tumble, ramp(t, 0.14, 0.65))
        return mix(tumble, fallen, ramp(t, 0.65, 1.25))

    bake = K['bake']
    return [
        ('Idle', bake(rig, 'Player_Idle', BOB, lambda t: stance(rig, IDLE, w * t), loop=True)),
        ('LeanLeft', bake(rig, 'Player_LeanLeft', BOB, lambda t: stance(rig, LEAN_L, w * t), loop=True)),
        ('LeanRight', bake(rig, 'Player_LeanRight', BOB, lambda t: stance(rig, LEAN_R, w * t), loop=True)),
        ('Hit', bake(rig, 'Player_Hit', 0.5, hit)),
        ('Defeat', bake(rig, 'Player_Defeat', 1.4, defeat)),
    ]


def board():
    """A stand-in hoverboard under her feet, for the filmstrip only (it is not exported)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.0, depth=0.03, location=(0, 0.01, -0.016))
    ob = bpy.context.object
    ob.name = 'StripBoard'
    ob.scale = (0.19, 0.62, 1.0)
    m = bpy.data.materials.new('StripBoard')
    m.use_nodes = True
    m.node_tree.nodes.clear()
    em = m.node_tree.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.42, 0.12, 0.75, 1)
    m.node_tree.links.new(em.outputs[0], m.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    ob.data.materials.append(m)
    return ob


def build(version=VERSION, export=True):
    rig = skeleton()
    made = clips(rig)
    out = []
    if export:
        out = [K['export_clip'](rig, act, os.path.join(OUT, f'Player@{name}.fbx')) for name, act in made]
    G = load('build_player_game.py')
    G['show_game'](True)
    board()
    out.append(K['filmstrip'](os.path.join(RENDERS, f'player_anims_v{version}.png'), rig, made,
                              cam_pos=(-3.3, -3.9, 1.9), target=(0.05, 0.05, 0.78), lens=85))
    return out


if __name__ == '__main__' and bpy.app.background:
    import sys
    print('ANIMS', build(export='--no-export' not in sys.argv))
