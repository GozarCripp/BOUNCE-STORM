"""Boss 3, Lady Lifeguard 9000 (GAME_DESIGN.md, art/ART_BIBLE.md section 6): deadpan, by-the-book rescue android.
Red hair in one sleek high tail, seam lines on the arms, yellow high-neck one-piece with a white chest band and
hip panels, red float pack, glowing visor-shades and an oversized whistle. Same base body, head shape and skeleton
as the rest of the cast.

Run in background Blender from the repo root, one step at a time (each saves art/blender/boss3.blend and renders):
    blender --background --python art/blender/build_boss3.py -- head       (first run: no .blend yet)
    blender --background art/blender/boss3.blend --python art/blender/build_boss3.py -- outfit | ring | game |
                                                                                skin | export
Steps follow Boss 1's 1a to 1f (build_boss1.py); the shared parts are in boss_kit.py.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND = os.path.join(HERE, 'boss3.blend')


def _load(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


K = _load('boss_kit.py')
B = K['base'](3)
RENDERS = K['RENDERS']
H, PK, CENTER = B['H'], B['PK'], B['CENTER']

SKIN, HAIR = '#E8B490', '#B5421F'
YELLOW, WHITE, RED, CYAN, SEAM = '#FFE14D', '#FFFFFF', '#E23B2E', '#52F2FF', '#6E7884'
RING_GREY, HULL_DARK, CHROME = '#DCDCDC', '#2C2350', '#DFE6F0'
B.update(SKIN=SKIN, HAIR=HAIR, RING_PINK=CYAN, PINK=RED)         # her ring colour; neon line in rescue red
FACE = dict(eye_top='#7FD9A4', eye_bottom='#2F9A5A', brow='#8A3218', lid=0.009, glance=0.0,
            brow_lift=(0.003, 0.003), brow_curve=(2.0, 2.0), brow_thick=0.0016, mouth='flat', blush=0.0)
TAIL = [Vector(p) for p in ((0, 0.150, 0.180), (0, 0.235, 0.020), (0, 0.245, -0.140), (0, 0.238, -0.300),
                            (0, 0.225, -0.450))]                  # head-local points down the spring chain


def mat(name, hexc):
    return PK['toon_mat']('Boss3_' + name, hexc)


# ---------------------------------------------------------------- step a: head, hair, visor
def high_tail():
    """One sleek high tail: up and back from the crown, then straight down behind the float pack."""
    parts = []
    for x in (-0.016, 0.0, 0.016):
        pts = [Vector((x * 0.6, 0.060, 0.125)), Vector((x, 0.150, 0.180)), Vector((x * 1.2, 0.232, 0.060)),
               Vector((x * 1.3, 0.246, -0.120)), Vector((x * 1.1, 0.240, -0.300)), Vector((x * 0.4, 0.224, -0.455))]
        parts.append(H['strand'](pts, [0.022, 0.030, 0.032, 0.030, 0.023, 0.0], res=6))
    return parts


def hair_parts():
    """Cap, bangs and side locks, then the tail strands last (their vertex range gets the spring chain)."""
    return [H['build_cap']()] + B['bangs']() + high_tail()


def visor(mats):
    """Wraparound visor-shades over the eyes: a glowing lens across the front, dark arms back to the ears."""
    n, rows = 28, []
    bm = bmesh.new()
    for z in (-0.034, -0.012, 0.010):
        row = []
        for i in range(n + 1):
            th = -1.75 + 3.5 * i / n
            lat = math.asin(z / H['RZ'])
            u = Vector((math.sin(th) * math.cos(lat), -math.cos(th) * math.cos(lat), math.sin(lat)))
            p = H['head_point'](u.normalized())
            p += Vector((p.x, p.y, 0)).normalized() * (0.023 if abs(th) < 1.1 else 0.016)
            row.append((bm.verts.new(p), th))
        rows.append(row)
    for j in range(2):
        for i in range(n):
            f = bm.faces.new((rows[j][i][0], rows[j][i + 1][0], rows[j + 1][i + 1][0], rows[j + 1][i][0]))
            f.material_index = 0 if abs(rows[j][i][1] + 1.75 / n) < 1.05 else 1
    ob = K['prop'](B, 'Boss3_Visor', bm, mats, loc=CENTER, outline=0.003)
    th = ob.modifiers.new('Thickness', 'SOLIDIFY')
    th.thickness, th.offset = 0.004, 1
    return ob


def hair_tie(mats):
    bm = bmesh.new()
    K['blob'](bm, Vector((0, 0, 0)), (0.036, 0.030, 0.022), 0, u=12, v=6, rot=Matrix.Rotation(-0.75, 4, 'X'))
    return K['prop'](B, 'Boss3_Tie', bm, mats, loc=CENTER + Vector((0, 0.092, 0.150)))


def build_head():
    K['empty_scene']()
    root, head, out = K['head_base'](B, FACE)
    hair = B['join_bms']('Boss3_Hair', hair_parts(), [mat('Hair', HAIR), out], CENTER)
    sol = hair.modifiers.new('Thickness', 'SOLIDIFY')
    sol.thickness, sol.offset = 0.006, -1
    H['outline'](hair, 0.0035)
    vis = visor([mat('Visor', CYAN), mat('Dark', HULL_DARK)])
    tie = hair_tie([mat('Red', RED)])
    rep = K['adopt'](B, [head, hair, vis, tie])
    K['head_sheet'](B, os.path.join(RENDERS, 'boss3_head_v1.png'), cam_y=-2.6, cam_z=-0.10,
                    views=(0, 35, 90, 160), size=(560, 820))
    return rep


# ---------------------------------------------------------------- step b: outfit
# High-neck sleeveless one-piece (white collar, chest band and hip panels), seam rings on the arms, red float
# pack on her back, oversized whistle on a lanyard. Garments are cut from the body surface, so they fit and
# share its skin weights.
LEG, WAIST, ARM, TOP, COLLAR = 0.745, 0.98, 1.17, 1.36, 1.385
BAND = (1.195, 1.250)
SEAM_X, SEAM_W = (0.245, 0.430), 0.008


def one_piece(body, mats):
    O = _load('build_player_outfit.py')

    def keep(c):
        ax, z = abs(c.x), c.z
        if z < LEG or z > COLLAR:
            return False
        if z <= WAIST:
            return ax <= 0.25
        if z <= ARM:
            return ax <= 0.16
        if z <= TOP:
            return ax <= 0.132
        return ax <= 0.075                               # collar round the neck

    def trim(c):                                         # white: collar, chest band, hip panels, leg hems
        ax, z = abs(c.x), c.z
        return z > TOP - 0.004 or BAND[0] < z < BAND[1] or (ax > 0.105 and z < 0.955) or z < LEG + 0.014

    Z, X = O['Z'], O['X']
    planes = [Z(LEG), Z(WAIST), Z(ARM), Z(TOP), Z(COLLAR), Z(TOP - 0.004), Z(BAND[0]), Z(BAND[1]), Z(0.955),
              Z(LEG + 0.014)]
    for s in (1, -1):
        planes += [X(0.25 * s), X(0.16 * s), X(0.132 * s), X(0.075 * s), X(0.105 * s)]

    def chest(co):
        return abs(co.x) < 0.125 and co.y < 0.0 and 1.05 < co.z < 1.30

    return O['garment'](body, 'Boss3_Suit', planes, keep, trim, 0.0045, mats, smooth=(chest, 40))


def seams(body, mats):
    """Android panel seams: thin rings round each upper arm and forearm."""
    O = _load('build_player_outfit.py')

    def keep(c):
        return c.z > 1.15 and any(x <= abs(c.x) <= x + SEAM_W for x in SEAM_X)

    planes = []
    for s in (1, -1):
        for x in SEAM_X:
            planes += [O['X'](x * s), O['X']((x + SEAM_W) * s)]
    ob = O['garment'](body, 'Boss3_Seams', planes, keep, lambda c: False, 0.002, mats)
    ob.modifiers['Thickness'].thickness = 0.0015
    return ob


def float_pack(body, mats):
    """Red rescue float pack on her back: two tubes side by side with a white strap band."""
    hit, _ = K['body_ray'](body, (0.0, 1.0, 1.20), (0, -1, 0))
    bm = bmesh.new()
    for s in (1, -1):
        K['blob'](bm, Vector((0.056 * s, 0, 0)), (0.058, 0.040, 0.150), 0, u=12, v=9)
    K['blob'](bm, Vector((0, 0, 0.02)), (0.122, 0.044, 0.024), 1, u=14, v=6)
    return K['prop'](B, 'Boss3_Pack', bm, mats, loc=hit + Vector((0, 0.030, 0)))


def whistle(body, mats):
    """Oversized whistle on the chest band, hung from a lanyard round the collar."""
    hit, _ = K['body_ray'](body, (0.0, -1.0, 1.215), (0, 1, 0))
    c = hit + Vector((0, -0.026, 0))
    bm = bmesh.new()
    K['blob'](bm, Vector((0, 0, 0)), (0.036, 0.021, 0.036), 0, u=14, v=8)                    # chamber
    K['blob'](bm, Vector((0.046, 0, 0.018)), (0.034, 0.016, 0.014), 1, u=10, v=6)           # mouthpiece
    K['blob'](bm, Vector((0.004, -0.019, 0.004)), (0.013, 0.005, 0.013), 2, u=8, v=5)       # sound hole
    for s in (1, -1):
        pts = []
        for x, z in ((0.060 * s, 1.335), (0.050 * s, 1.315), (0.036 * s, 1.290), (0.016 * s, 1.255)):
            p, _ = K['body_ray'](body, (x, -1.0, z), (0, 1, 0))
            if p is not None:
                pts.append(p + Vector((0, -0.012, 0)) - c)
        pts.append(Vector((0, 0, 0.034)))
        K['add_bm'](bm, H['strand'](pts, [0.0045] * len(pts), res=4, bevel_res=1), slot=2)
    return K['prop'](B, 'Boss3_Whistle', bm, mats, loc=c, outline=0.0025)


def build_outfit():
    K['drop'](('Boss3_Suit', 'Boss3_Seams', 'Boss3_Pack', 'Boss3_Whistle'))
    out = PK['outline_mat']()
    body = bpy.data.objects['Boss3_Body']
    yellow, white, red = mat('Yellow', YELLOW), mat('White', WHITE), mat('Red', RED)
    seam, chrome, dark = mat('Seam', SEAM), mat('Chrome', CHROME), mat('Dark', HULL_DARK)
    parts = [one_piece(body, [yellow, white, out]), seams(body, [seam, seam, out]),
             float_pack(body, [red, white]), whistle(body, [red, chrome, dark])]
    rep = K['adopt'](B, parts)
    B['figure_sheet'](os.path.join(RENDERS, 'boss3_outfit_v1.png'))
    return rep


# ---------------------------------------------------------------- step c: battle ring (Boss 1's, in her colours)
def build_ring():
    rep = B['battle_ring']()
    B['figure_sheet'](os.path.join(RENDERS, 'boss3_ring_v1.png'), views=(0, 35, 180), size=(760, 760), ortho=3.1,
                      elev=18.0, aim_z=1.05)
    return rep


# ---------------------------------------------------------------- step d: game mesh
PATCHES = [YELLOW, WHITE, RED, CYAN, SEAM, RING_GREY, HULL_DARK, CHROME]


def build_game():
    G = _load('build_player_game.py')
    B['PATCHES'] = PATCHES
    for o in list(G['col']().objects):
        bpy.data.objects.remove(o)
    M = bpy.data.materials
    b = B['_game_body'](G)
    G['cut_wrists'](b)
    hl, hr_ = G['hands']()
    hd = G['head']()
    hair = K['game_hair'](B, G, hair_parts, {'Tail': 3})
    suit = B['_strip'](G, one_piece(b, [M['Boss3_Yellow'], M['Boss3_White']]))
    seam = B['_strip'](G, seams(b, [M['Boss3_Seam'], M['Boss3_Seam']]))
    vis = G['accessory']('Boss3_Visor', 'Game_Visor')
    tie = G['accessory']('Boss3_Tie', 'Game_Tie')
    pack = G['accessory']('Boss3_Pack', 'Game_Pack', decimate=0.6)
    wh = G['accessory']('Boss3_Whistle', 'Game_Whistle', decimate=0.6)
    ring = K['low_ring'](B, G)
    G['drop_hidden_skin'](b, [suit])
    G['drop_head_under_cap'](hd)
    for _ in range(2):
        G['tuck_skin'](b, suit)
    img = bpy.data.images.get('boss3_gear_atlas')
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new('boss3_gear_atlas', B['ATLAS'], B['ATLAS'])
    B['_uv_by_slot'](suit, [YELLOW, WHITE])
    B['_uv_by_slot'](seam, [SEAM, SEAM])
    B['_uv_by_slot'](vis, [CYAN, HULL_DARK])
    B['_uv_by_slot'](tie, [RED])
    B['_uv_by_slot'](pack, [RED, WHITE])
    B['_uv_by_slot'](wh, [RED, CHROME, HULL_DARK])
    for o in ring:                                       # ring slots: ring colour, grey, white, hull, chrome, neon
        B['_uv_by_slot'](o, [CYAN, RING_GREY, WHITE, HULL_DARK, CHROME, RED])
    m_skin = G['toon']('Game_Skin', image=B['_skin_atlas'](G))
    m_hair = G['toon']('Game_Hair', hex_=HAIR)
    m_gear = G['toon']('Game_Gear', image=img)
    for o in (b, hl, hr_):
        G['set_mat'](o, m_skin)
        G['flat_uv'](o, G['SKIN_UV'])
    G['set_mat'](hd, m_skin)
    G['set_mat'](hair, m_hair)
    for o in [suit, seam, vis, tie, pack, wh] + ring:
        G['set_mat'](o, m_gear)
    B['_paint_patches'](G, img)
    G['save_image'](img, os.path.join(B['TEX_DIR'], 'boss3_gear_atlas.png'))
    K['finish_ring']()
    rep = K['game_report'](G)
    B['game_sheet'](os.path.join(RENDERS, 'boss3_game_v1.png'), views=(0, 35, 180), size=(760, 760), ortho=3.1,
                    elev=18.0, aim_z=1.05)
    return rep


# ---------------------------------------------------------------- step e: skinning
def chains():
    return {'Tail': [CENTER + p for p in TAIL]}


def build_skin():
    rigid = {'Game_Visor': 'Head', 'Game_Tie': 'Head', 'Game_Pack': 'UpperChest', 'Game_Whistle': 'UpperChest'}
    return K['skin'](B, chains(), ['Game_Body', 'Game_Suit', 'Game_Seams'], rigid,
                     soft=('Game_Body', 'Game_Seams'))


# ---------------------------------------------------------------- step f: intro pose, FBX
def rest_arm(sk, side, x):
    """The arm resting on the tube, as the prefab's resting pose has it."""
    B['_aim'](sk, side + 'UpperArm', (x * 1.0, -0.15, -0.45))
    B['_aim'](sk, side + 'LowerArm', (x * 0.8, -0.55, -0.12))
    B['_aim'](sk, side + 'Hand', (x * 0.7, -0.65, -0.25))


def intro_pose():
    """'Halt. No running on the pool deck.': bolt upright, right arm straight out with the palm up in a stop
    sign, left arm on the tube, face level."""
    sk = bpy.data.objects['Boss3Skeleton']
    B['rest_pose'](sk)
    B['_aim'](sk, 'RightUpperArm', (-0.42, -0.88, 0.08))
    B['_aim'](sk, 'RightLowerArm', (-0.20, -0.95, 0.12))
    B['_aim'](sk, 'RightHand', (-0.05, -0.25, 1.0))
    rest_arm(sk, 'Left', 1.0)
    B['_turn'](sk, 'Tail2', 'X', 4)
    return sk


def build_export():
    intro_pose()
    B['game_shot'](os.path.join(RENDERS, 'boss3_intro_v1.png'), (-1.5, -4.3, 1.85), (0.0, 0.0, 1.22), lens=62,
                   size=(1000, 1000))
    B['rest_pose']()
    return B['export_fbx']()


STEPS = {'head': build_head, 'outfit': build_outfit, 'ring': build_ring, 'game': build_game, 'skin': build_skin,
         'export': build_export}

if __name__ == '__main__':
    import json
    step = sys.argv[sys.argv.index('--') + 1]
    rep = STEPS[step]()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print('BOSS3 ' + step + ' ' + json.dumps(rep, indent=1, default=str))
