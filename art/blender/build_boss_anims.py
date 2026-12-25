# Boss 2 (Captain Coco-Bomba) and Boss 3 (Lady Lifeguard 9000) animation clips, made the same way as Boss 1's
# (build_boss1_anims.py, whose seated-pose helpers this reuses): by script on the boss's skeleton, one
# skeleton-only FBX a clip for Unity's Humanoid rig, and a filmstrip for David.
#   unity/Assets/_Game/Art/Characters/Boss<N>/Animations/Boss<N>@Idle.fbx    loop, 3 s
#   .../Boss<N>@Intro.fbx    2.2 s: wind-up, then into build_boss<N>.intro_pose() and holds
#   .../Boss<N>@Hit.fbx      0.45 s flinch, starts and ends on Idle's first frame
#   .../Boss<N>@Defeat.fbx   1.6 s, holds its last frame
#   art/renders/boss<N>_anims_v1.png   filmstrip
# Boss 2 is loose and laughing: a wide lazy sway, head thrown back, a big flexed-arm intro, a defeat that throws
# her arms up before she slumps. Boss 3 is an android: almost still, her head ticking between two headings, a
# straight snap into the halt sign with no swing past it, and a defeat that is a power-down in steps.
# They sit in their rings: hips and legs stay put. Hair chains, chest and soft bones are not keyed (Unity's
# spring bones move them). Left and right are HER left and right (her left is +X in Blender).
# Run without the Blender window (nothing is saved to the .blend):
#   blender --background art/blender/boss2.blend --python art/blender/build_boss_anims.py -- 2
#   blender --background art/blender/boss3.blend --python art/blender/build_boss_anims.py -- 3
import bpy, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SWAY = 3.0
REST = ((1.0, -0.15, -0.45), (0.8, -0.55, -0.12), (0.7, -0.65, -0.25))      # an arm on the tube


def base(n):
    """build_boss1_anims.py with every Boss1 renamed: seat(), both(), outlines() and the output folders."""
    src = open(os.path.join(HERE, 'build_boss1_anims.py'), encoding='utf-8').read()
    ns = {'__file__': os.path.join(HERE, 'build_boss1_anims.py')}
    exec(src.replace('Boss1', f'Boss{n}').replace('boss1', f'boss{n}'), ns)
    return ns


def power_pose(A, n, rig):
    """The approved intro pose from the boss's own build script, as a kit pose (hair chain left to the springs)."""
    Bn = A['load'](f'build_boss{n}.py')
    Bn['intro_pose']()
    power = A['K']['from_skeleton'](rig)
    Bn['B']['rest_pose'](rig.sk)
    for name in rig.names:
        if name.startswith(('Cape', 'Tail')):
            power.q[name].identity()
    return power


# ---------------------------------------------------------------- Boss 2: laid-back, laughing
def clips2(A, rig):
    K, seat, both = A['K'], A['seat'], A['both']
    mix, ramp = K['mix'], K['ramp']
    w = 2 * math.pi / SWAY

    def idle(phase):
        s, c = math.sin(phase), math.sin(phase - 0.9)
        laugh = max(0.0, math.sin(2 * phase)) * abs(math.sin(8 * phase))      # two short chuckles a sway
        lift = 0.04 * math.sin(2 * phase)
        return seat(rig, arms=both((1.0, -0.15, -0.45 + lift), (0.8, -0.55, -0.12 + lift), REST[2]),
                    spine=(-3.0 - 1.5 * laugh, 4.0 * s, 4.5 * s), chest=(-2.0 - 2.0 * laugh, -2.0 * s, 0),
                    head=(-6.0 - 4.0 * laugh + 2.0 * c, 6.0 * c, -6.0 * s), fingers=10.0)

    idle0 = idle(0.0)
    power = power_pose(A, 2, rig)
    # wind-up: leans forward over the tube, fist drawn down beside her
    windup = seat(rig, spine=(10, 0, 10), chest=(6, 0, 4), head=(8, 4, -8),
                  arms={'Right': ((-0.75, -0.30, -0.55), (-0.35, -0.75, 0.20), (-0.2, -0.6, 0.5)), 'Left': REST},
                  fingers=60.0)
    flinch = seat(rig, both((1.0, -0.20, -0.20), (0.7, -0.60, 0.25), (0.5, -0.5, 0.7)),
                  spine=(-7, 0, -6), chest=(-5, 0, 0), head=(-10, 5, -10), fingers=-4.0)
    recoil = seat(rig, both((1.0, -0.20, 0.05), (0.7, -0.50, 0.55), (0.5, -0.3, 0.8)),
                  spine=(-14, 0, -8), chest=(-10, 0, 0), head=(-20, 8, -12), fingers=-6.0)
    thrown = seat(rig, both((0.75, 0.0, 0.65), (0.45, -0.10, 0.90), (0.3, -0.1, 1.0)),
                  spine=(-18, -4, 4), chest=(-14, 0, 0), head=(-28, -6, 8), fingers=-6.0)
    slump = seat(rig, both((1.0, 0.20, -0.45), (0.9, 0.10, -0.40), (0.7, 0.1, -0.7)),
                 spine=(-16, -5, 6), chest=(-10, -4, 0), head=(-24, -10, 10), fingers=25.0)   # flat on her back, spent

    def intro(t):
        if t < 0.55:
            return mix(idle0, windup, ramp(t, 0.0, 0.55))
        return mix(windup, power, K['overshoot'](min((t - 0.55) / 0.35, 1.0), 2.6))

    def hit(t):
        return mix(idle0, flinch, ramp(t, 0.0, 0.06) * (1 - ramp(t, 0.13, 0.45)))

    def defeat(t):
        if t < 0.15:
            return mix(idle0, recoil, ramp(t, 0.0, 0.15))
        if t < 0.6:
            return mix(recoil, thrown, ramp(t, 0.15, 0.6))
        return mix(thrown, slump, ramp(t, 0.75, 1.4))

    bake = K['bake']
    return [('Idle', bake(rig, 'Boss2_Idle', SWAY, lambda t: idle(w * t), loop=True)),
            ('Intro', bake(rig, 'Boss2_Intro', 2.2, intro)),
            ('Hit', bake(rig, 'Boss2_Hit', 0.45, hit)),
            ('Defeat', bake(rig, 'Boss2_Defeat', 1.6, defeat))]


# ---------------------------------------------------------------- Boss 3: android, by the book
def step(x, sharp=6.0):
    """A sine pushed towards a square wave: holds at each end and moves between them quickly."""
    return math.tanh(sharp * math.sin(x)) / math.tanh(sharp)


def clips3(A, rig):
    K, seat, both = A['K'], A['seat'], A['both']
    mix, ramp = K['mix'], K['ramp']
    w = 2 * math.pi / SWAY

    def idle(phase):
        scan = step(phase)                                # head ticks between two headings and holds
        hum = math.sin(2 * phase)
        return seat(rig, spine=(-1.0, 0, 0.6 * scan), chest=(-1.0 + 0.3 * hum, 0, 0),
                    head=(0.0, 0, -9.0 * scan), fingers=4.0)

    idle0 = idle(0.0)
    power = power_pose(A, 3, rig)
    # wind-up: forearm folded flat across her chest, like a salute held ready
    windup = seat(rig, spine=(-1, 0, 0), chest=(-1, 0, 0), head=(0, 0, 0),
                  arms={'Right': ((-0.55, -0.45, -0.70), (0.80, -0.55, 0.20), (0.9, -0.3, 0.3)), 'Left': REST},
                  fingers=0.0)
    flinch = seat(rig, both((1.0, -0.15, -0.38), (0.8, -0.55, -0.02), REST[2]),
                  spine=(-5, 0, 0), chest=(-3, 0, 0), head=(-4, 0, 14), fingers=0.0)        # a jolt and a head glitch
    jolt = seat(rig, both((1.0, -0.15, -0.20), (0.8, -0.50, 0.25), (0.6, -0.5, 0.6)),
                spine=(-8, 0, 6), chest=(-5, 0, 0), head=(-6, 0, -18), fingers=-4.0)
    sag1 = seat(rig, both((1.0, -0.15, -0.50), (0.85, -0.45, -0.25), (0.7, -0.5, -0.5)),
                spine=(6, 0, 3), chest=(4, 0, 0), head=(10, 0, 12), fingers=10.0)
    sag2 = seat(rig, both((1.0, -0.20, -0.52), (0.9, -0.35, -0.38), (0.6, -0.3, -0.8)),
                spine=(14, 0, -2), chest=(10, 0, 0), head=(22, 0, -8), fingers=20.0)
    off = seat(rig, both((1.0, -0.25, -0.52), (0.9, -0.30, -0.42), (0.6, -0.3, -0.8)),
               spine=(20, 0, 0), chest=(14, 0, 0), head=(34, 0, 0), fingers=30.0)           # powered down, chin on chest

    def intro(t):
        if t < 0.45:
            return mix(idle0, windup, ramp(t, 0.0, 0.25))             # folds in, then holds dead still
        return mix(windup, power, ramp(t, 0.45, 0.62))                # one straight snap, no swing past

    def hit(t):
        return mix(idle0, flinch, ramp(t, 0.0, 0.04) * (1 - ramp(t, 0.20, 0.42)))

    def defeat(t):                                                    # power-down in steps, each one held
        if t < 0.12:
            return mix(idle0, jolt, ramp(t, 0.0, 0.12))
        if t < 0.55:
            return mix(jolt, sag1, ramp(t, 0.30, 0.42))
        if t < 0.95:
            return mix(sag1, sag2, ramp(t, 0.68, 0.80))
        return mix(sag2, off, ramp(t, 1.10, 1.30))

    bake = K['bake']
    return [('Idle', bake(rig, 'Boss3_Idle', SWAY, lambda t: idle(w * t), loop=True)),
            ('Intro', bake(rig, 'Boss3_Intro', 2.2, intro)),
            ('Hit', bake(rig, 'Boss3_Hit', 0.45, hit)),
            ('Defeat', bake(rig, 'Boss3_Defeat', 1.6, defeat))]


def build(n, export=True, version=1):
    A = base(n)
    K = A['K']
    rig = K['Rig'](bpy.data.objects[f'Boss{n}Skeleton'])
    made = {2: clips2, 3: clips3}[n](A, rig)
    out = []
    if export:
        os.makedirs(A['OUT'], exist_ok=True)
        out = [K['export_clip'](rig, act, os.path.join(A['OUT'], f'Boss{n}@{name}.fbx')) for name, act in made]
    A['outlines']()
    out.append(K['filmstrip'](os.path.join(A['RENDERS'], f'boss{n}_anims_v{version}.png'), rig, made,
                              cam_pos=(-3.4, -4.4, 2.1), target=(0.0, 0.0, 1.36), lens=120, cell=(330, 400)))
    return out


if __name__ == '__main__' and bpy.app.background:
    args = sys.argv[sys.argv.index('--') + 1:]
    print('ANIMS', build(int(args[0]), export='--no-export' not in args))
