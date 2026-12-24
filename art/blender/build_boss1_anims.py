# Boss 1 (Admiral Aqua-Zeta) animation clips (TODO Phase 4, "Character animation"): made by script on
# Boss1Skeleton, exported as one skeleton-only FBX a clip for Unity's Humanoid rig, with a filmstrip for David.
#   unity/Assets/_Game/Art/Characters/Boss1/Animations/Boss1@Idle.fbx    loop, 3 s: smug sway, fingers drumming
#   .../Boss1@Intro.fbx    2.2 s: wind-up, then snaps into build_boss1.intro_pose() ("Fleet, open fire!") and holds
#   .../Boss1@Hit.fbx      0.45 s flinch, starts and ends on Idle's first frame
#   .../Boss1@Defeat.fbx   1.6 s: recoil, arms thrown up, slumps over the tube; holds its last frame
#   art/renders/boss1_anims_v<N>.png   filmstrip
# She sits in her ring: hips and legs stay put, the clips move spine, head, arms and fingers. Her resting arms
# are the ones make_boss1_prefab.cs saves on the bones (on the tube). Twin tails and chest are not keyed: the
# spring bones move them in Unity. Left and right are HER left and right (her left is +X in Blender).
# Run without the Blender window (nothing is saved to boss1.blend):
#   blender --background art/blender/boss1.blend --python art/blender/build_boss1_anims.py
# or through the MCP add-on with boss1.blend open:
#   ns = {'__file__': r"...\build_boss1_anims.py"}; exec(open(ns['__file__']).read(), ns); ns['build']()
import bpy, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Characters', 'Boss1', 'Animations')
RENDERS = os.path.join(ROOT, 'art', 'renders')
VERSION = 1


def load(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


K = load('anim_kit.py')
mix, ramp = K['mix'], K['ramp']
SWAY = 3.0                               # seconds: one idle sway
FINGERS = ('Index', 'Middle', 'Ring', 'Little')


# ---------------------------------------------------------------- poses
def seat(rig, arms=None, spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), fingers=14.0):
    """Seated pose. arms: side -> (upper, fore, hand) world directions (default: resting on the tube, the same
    aims as make_boss1_prefab.cs). spine / chest / head: degrees about world X (+ = bow forward), Y, Z."""
    p = rig.pose()
    for bone, (x, y, z) in (('Spine', spine), ('Chest', chest), ('Head', head)):
        p.turn(bone, 'Z', z).turn(bone, 'X', x).turn(bone, 'Y', y)
    for side, sx in (('Left', 1.0), ('Right', -1.0)):
        up, fo, ha = (arms or {}).get(side, ((1.0, -0.15, -0.45), (0.8, -0.55, -0.12), (0.7, -0.65, -0.25)))
        for bone, d in ((f'{side}UpperArm', up), (f'{side}LowerArm', fo), (f'{side}Hand', ha)):
            p.aim(bone, (d[0] * sx, d[1], d[2]))
        p.curl(side, FINGERS, (fingers, fingers * 1.2, fingers * 0.8))
    return p


def both(up, fo, ha):
    return {'Left': (up, fo, ha), 'Right': (up, fo, ha)}


def idle(rig, phase):
    s, c = math.sin(phase), math.sin(phase - 0.9)
    breath = math.sin(2 * phase)
    lift = 0.03 * breath
    p = seat(rig, arms=both((1.0, -0.15, -0.45 + lift), (0.8, -0.55, -0.12 + lift), (0.7, -0.65, -0.25)),
             spine=(0.8 * breath, 2.5 * s, 2.0 * s), chest=(1.2 * breath, -1.5 * s, 0),
             head=(-3.0 + 1.5 * c, 5.0 * c, -4.0 * s))
    for i, f in enumerate(FINGERS):                               # right hand drums on the tube, little finger first
        tap = max(0.0, math.sin(4 * phase - 0.7 * (3 - i)))
        p.curl('Right', (f,), (14 - 16 * tap, 17, 11))
    return p


def clips(rig):
    w = 2 * math.pi / SWAY
    idle0 = idle(rig, 0.0)
    B = load('build_boss1.py')
    B['intro_pose']()                                             # the approved "Fleet, open fire!" pose
    power = K['from_skeleton'](rig)
    B['rest_pose'](rig.sk)
    for n in rig.names:                                           # her drills are spring bones in Unity
        if n.startswith('TwinTail'):
            power.q[n].identity()
    # wind-up: turned away, pointing arm drawn up across her chest, chin down, eyes on the player
    windup = seat(rig, spine=(4, 0, -16), chest=(4, 0, -6), head=(10, -6, 14),
                  arms={'Right': ((-0.15, -0.85, -0.25), (-0.75, -0.30, 0.55), (-0.6, -0.2, 0.75)),
                        'Left': ((1.0, -0.15, -0.45), (0.8, -0.55, -0.12), (0.7, -0.65, -0.25))}, fingers=40.0)
    flinch = seat(rig, both((1.0, -0.20, -0.15), (0.7, -0.60, 0.30), (0.5, -0.5, 0.7)),
                  spine=(-9, 0, 5), chest=(-6, 0, 0), head=(-14, -6, 12), fingers=-4.0)
    recoil = seat(rig, both((1.0, -0.20, 0.05), (0.7, -0.50, 0.55), (0.5, -0.3, 0.8)),
                  spine=(-14, 0, 8), chest=(-10, 0, 0), head=(-22, -8, 14), fingers=-6.0)
    thrown = seat(rig, both((0.60, 0.0, 0.75), (0.30, -0.10, 0.95), (0.2, -0.1, 1.0)),
                  spine=(-16, 4, -4), chest=(-12, 0, 0), head=(-26, 6, -8), fingers=-6.0)
    slump = seat(rig, both((1.0, -0.25, -0.50), (0.9, -0.35, -0.40), (0.6, -0.3, -0.8)),
                 spine=(18, 5, 0), chest=(14, 4, 0), head=(30, 12, 6), fingers=30.0)

    def intro(t):
        if t < 0.5:
            return mix(idle0, windup, ramp(t, 0.0, 0.5))
        k = K['overshoot'](min((t - 0.5) / 0.3, 1.0), 2.2)        # snap out, swing past, settle
        return mix(windup, power, k)

    def hit(t):
        return mix(idle0, flinch, ramp(t, 0.0, 0.06) * (1 - ramp(t, 0.13, 0.45)))

    def defeat(t):
        if t < 0.15:
            return mix(idle0, recoil, ramp(t, 0.0, 0.15))
        if t < 0.6:
            return mix(recoil, thrown, ramp(t, 0.15, 0.6))
        return mix(thrown, slump, ramp(t, 0.75, 1.4))

    bake = K['bake']
    return [
        ('Idle', bake(rig, 'Boss1_Idle', SWAY, lambda t: idle(rig, w * t), loop=True)),
        ('Intro', bake(rig, 'Boss1_Intro', 2.2, intro)),
        ('Hit', bake(rig, 'Boss1_Hit', 0.45, hit)),
        ('Defeat', bake(rig, 'Boss1_Defeat', 1.6, defeat)),
    ]


def outlines(outline=0.005):
    """Render the game mesh with outline shells and hide everything else (in memory only)."""
    PK = load('build_pickups.py')
    om = PK['outline_mat']()
    game = [o for o in bpy.data.collections['Game'].objects if o.type == 'MESH']
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            o.hide_render = o not in game
    for o in game:
        if o.modifiers.get('PREVIEW_Outline') is None:
            o.data.materials.append(om)
            md = o.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
            md.thickness, md.offset, md.use_flip_normals, md.material_offset = outline, 1, True, 10


def build(version=VERSION, export=True):
    rig = K['Rig'](bpy.data.objects['Boss1Skeleton'])
    made = clips(rig)
    out = []
    if export:
        out = [K['export_clip'](rig, act, os.path.join(OUT, f'Boss1@{name}.fbx')) for name, act in made]
    outlines()
    out.append(K['filmstrip'](os.path.join(RENDERS, f'boss1_anims_v{version}.png'), rig, made,
                              cam_pos=(-3.4, -4.4, 2.1), target=(0.0, 0.0, 1.36), lens=120, cell=(330, 400)))
    return out


if __name__ == '__main__' and bpy.app.background:
    import sys
    print('ANIMS', build(export='--no-export' not in sys.argv))
