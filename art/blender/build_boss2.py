"""Boss 2, Captain Coco-Bomba (GAME_DESIGN.md, art/ART_BIBLE.md section 6): laid-back powerhouse who laughs while
firing. Deep skin, black hip-length hair like a cape, green/black striped rash-guard crop top and board shorts,
orange sarong at one hip, coconut-shell bandolier. Same base body, head shape and skeleton as the rest of the cast.

Run in background Blender from the repo root, one step at a time (each saves art/blender/boss2.blend and renders):
    blender --background --python art/blender/build_boss2.py -- head       (first run: no .blend yet)
    blender --background art/blender/boss2.blend --python art/blender/build_boss2.py -- outfit | ring | game |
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
BLEND = os.path.join(HERE, 'boss2.blend')


def _load(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


K = _load('boss_kit.py')
B = K['base'](2)
RENDERS = K['RENDERS']
H, PK, CENTER = B['H'], B['PK'], B['CENTER']

SKIN, HAIR = '#B97A52', '#1C1420'
GREEN, BLACK, ORANGE = '#7CFF4F', '#16131C', '#FF8A2A'
COCONUT, STRAP, WHITE = '#6B4426', '#3A2414', '#FFFFFF'
RING, RING_GREY, HULL_DARK, CHROME = '#FFE14D', '#DCDCDC', '#2C2350', '#DFE6F0'
B.update(SKIN=SKIN, HAIR=HAIR, RING_PINK=RING, PINK=GREEN)       # her ring colour; neon lines in palm green
FACE = dict(eye_top='#C99A5A', eye_bottom='#3A2210', brow=HAIR, lid=0.0115, glance=0.0, brow_lift=(0.009, 0.009),
            brow_curve=(9.0, 9.0), brow_thick=0.0018, mouth='grin', blush=0.25)
CAPE = [Vector((0, 0.120, 0.03 - 0.15 * k)) for k in range(5)]      # head-local points down the spring chain


def mat(name, hexc):
    return PK['toon_mat']('Boss2_' + name, hexc)


# ---------------------------------------------------------------- step a: head and hair
def cape():
    """Hip-length hair as a cape: six heavy locks from the crown, down behind the shoulders to the hips."""
    parts = []
    for i, x in enumerate((-0.105, -0.063, -0.021, 0.021, 0.063, 0.105)):
        wave = 0.008 if i % 2 else -0.004
        pts = [Vector((x * 0.45, 0.055, 0.110)), Vector((x * 0.95, 0.118, 0.030)),
               Vector((x * 1.20, 0.128 + wave, -0.120)), Vector((x * 1.45, 0.120 - wave, -0.300)),
               Vector((x * 1.55, 0.128 + wave, -0.450)), Vector((x * 1.40, 0.118, -0.575 + 0.02 * (i % 2)))]
        parts.append(H['strand'](pts, [0.030, 0.046, 0.052, 0.052, 0.042, 0.0], res=6))
    return parts


def front_locks():
    """Two long locks falling in front of the shoulders, framing the face."""
    parts = []
    for s in (1, -1):
        pts = [Vector((0.070 * s, -0.030, 0.075)), Vector((0.100 * s, -0.058, -0.010)),
               Vector((0.108 * s, -0.050, -0.120)), Vector((0.118 * s, -0.062, -0.250)),
               Vector((0.108 * s, -0.070, -0.340))]
        parts.append(H['strand'](pts, [0.022, 0.024, 0.022, 0.017, 0.0]))
    return parts


def hair_parts():
    """Cap, swept bangs, front locks, then the cape locks last (their vertex range gets the spring chain)."""
    return [H['build_cap']()] + B['bangs']()[:7] + front_locks() + cape()


def build_head():
    K['empty_scene']()
    root, head, out = K['head_base'](B, FACE)
    hair = B['join_bms']('Boss2_Hair', hair_parts(), [mat('Hair', HAIR), out], CENTER)
    sol = hair.modifiers.new('Thickness', 'SOLIDIFY')
    sol.thickness, sol.offset = 0.006, -1
    H['outline'](hair, 0.0035)
    rep = K['adopt'](B, [head, hair])
    K['head_sheet'](B, os.path.join(RENDERS, 'boss2_head_v1.png'), cam_y=-2.6, cam_z=-0.16,
                    views=(0, 35, 90, 160), size=(560, 820))
    return rep


# ---------------------------------------------------------------- step b: outfit
# Striped rash-guard crop top (crew neck, short black sleeves), striped board shorts, an orange sarong tied at her
# left hip, and a bandolier from her right shoulder to her left hip carrying four coconut shells.
# Garments are cut from the body surface (build_player_outfit.garment), so they fit and share its skin weights.
SPLIT_Y = -0.01
STRAP_A, STRAP_B, STRAP_W = (-0.085, 1.335), (0.135, 0.990), 0.021      # bandolier line in (x, z), half width
NUTS = (0.20, 0.39, 0.58, 0.77)                                         # places along the strap, shoulder to hip


def rash_guard(body, mats):
    O = _load('build_player_outfit.py')
    HEM, ARM, TOP, CUFF, NECK = 1.075, 1.17, 1.36, 0.30, 0.062
    T = 0.017

    def keep(c):
        ax, z = abs(c.x), c.z
        if z < HEM or z > TOP or ax > CUFF:
            return False
        if z <= ARM:
            return ax <= 0.15
        return not (ax < NECK and z > 1.318)             # crew neck

    def trim(c):                                         # black: hem band, sleeves, collar
        ax = abs(c.x)
        return c.z < HEM + T or ax > 0.185 or (ax < NECK + T and c.z > 1.30)

    Z, X = O['Z'], O['X']
    planes = [Z(HEM), Z(ARM), Z(TOP), Z(HEM + T), Z(1.318), Z(1.30)]
    for s in (1, -1):
        planes += [X(CUFF * s), X(0.15 * s), X(0.185 * s), X(NECK * s), X((NECK + T) * s)]

    def chest(co):
        return abs(co.x) < 0.125 and co.y < 0.0 and HEM + 0.02 < co.z < 1.29

    return O['garment'](body, 'Boss2_Top', planes, keep, trim, 0.0045, mats, smooth=(chest, 40))


def board_shorts(body, mats):
    O = _load('build_player_outfit.py')
    LEG, WAIST = 0.655, 0.965

    def keep(c):
        return LEG <= c.z <= WAIST and abs(c.x) < 0.25

    def trim(c):
        return c.z > WAIST - 0.024 or c.z < LEG + 0.018

    Z = O['Z']
    return O['garment'](body, 'Boss2_Shorts', [Z(LEG), Z(WAIST), Z(WAIST - 0.024), Z(LEG + 0.018)], keep, trim,
                        0.006, mats)


def sarong(body, mats):
    """Short wrap over the shorts: full length on her left hip, hem rising across to her right."""
    O = _load('build_player_outfit.py')
    TOP, LOW, EDGE = 0.985, 0.70, -0.115

    def hem(x):
        return LOW + 0.95 * max(0.0, 0.10 - x)

    def keep(c):
        return c.x > EDGE and hem(c.x) <= c.z <= TOP

    def trim(c):
        return c.z > TOP - 0.02

    Z, X = O['Z'], O['X']
    planes = [Z(TOP), Z(TOP - 0.02), Z(LOW), X(EDGE), X(0.10),
              ((0.10, 0, LOW), Vector((0.95, 0, 1)).normalized())]
    ob = O['garment'](body, 'Boss2_Sarong', planes, keep, trim, 0.013, mats)
    ob.modifiers['Thickness'].thickness = 0.004
    return ob


def bandolier(body, mats):
    O = _load('build_player_outfit.py')

    def keep(c):
        return 0.985 <= c.z <= 1.34 and B['_seg_dist'](c.x, c.z, STRAP_A, STRAP_B) <= STRAP_W

    Z = O['Z']
    planes = [Z(0.985), Z(1.34), B['_plane_line'](STRAP_A, STRAP_B, STRAP_W, 1),
              B['_plane_line'](STRAP_A, STRAP_B, -STRAP_W, 1)]
    ob = O['garment'](body, 'Boss2_Bandolier', planes, keep, lambda c: False, 0.016, mats)
    ob.modifiers['Thickness'].thickness = 0.005
    return ob


def coconuts(body, mats):
    """Four coconut shells on the front of the strap, each its own object so it can ride one bone."""
    obs = []
    for i, t in enumerate(NUTS):
        x = STRAP_A[0] + (STRAP_B[0] - STRAP_A[0]) * t
        z = STRAP_A[1] + (STRAP_B[1] - STRAP_A[1]) * t
        hit, nrm = K['body_ray'](body, (x, -1.0, z), (0, 1, 0))
        c = hit + nrm * 0.030
        bm = bmesh.new()
        K['blob'](bm, Vector((0, 0, 0)), (0.034, 0.030, 0.036), 0, u=14, v=9)
        for dx, dz in ((-0.010, 0.012), (0.010, 0.012), (0.0, -0.004)):        # the three "eyes" of a coconut
            K['blob'](bm, Vector((dx, -0.027, dz)), (0.0055, 0.004, 0.0055), 1, u=8, v=5)
        obs.append(K['prop'](B, f'Boss2_Coconut.{i + 1}', bm, mats, loc=c))
    return obs


def sarong_knot(body, mats):
    hit, nrm = K['body_ray'](body, (1.0, 0.0, 0.965), (-1, 0, 0))
    bm = bmesh.new()
    K['blob'](bm, Vector((0, 0, 0)), (0.026, 0.026, 0.022), 0)
    for k in (-1, 1):                                    # two tails of the knot
        K['blob'](bm, Vector((0.012, k * 0.022, -0.045)), (0.012, 0.016, 0.040), 0,
                  rot=Matrix.Rotation(k * 0.4, 4, 'X'))
    return K['prop'](B, 'Boss2_Knot', bm, mats, loc=hit + nrm * 0.022)


def build_outfit():
    K['drop'](('Boss2_Top', 'Boss2_Shorts', 'Boss2_Sarong', 'Boss2_Bandolier', 'Boss2_Coconut', 'Boss2_Knot'))
    out = PK['outline_mat']()
    body = bpy.data.objects['Boss2_Body']
    stripes = K['stripes_mat'](B, 'Boss2_Stripes', GREEN, BLACK)
    black, orange = mat('Black', BLACK), mat('Orange', ORANGE)
    strap, nut = mat('Strap', STRAP), mat('Coconut', COCONUT)
    parts = [rash_guard(body, [stripes, black, out]), board_shorts(body, [stripes, black, out]),
             sarong(body, [orange, orange, out]), bandolier(body, [strap, strap, out])]
    parts += coconuts(body, [nut, strap]) + [sarong_knot(body, [orange])]
    rep = K['adopt'](B, parts)
    B['figure_sheet'](os.path.join(RENDERS, 'boss2_outfit_v1.png'))
    return rep


# ---------------------------------------------------------------- step c: battle ring (Boss 1's, in her colours)
def build_ring():
    rep = B['battle_ring']()
    B['figure_sheet'](os.path.join(RENDERS, 'boss2_ring_v1.png'), views=(0, 35, 180), size=(760, 760), ortho=3.1,
                      elev=18.0, aim_z=1.05)
    return rep


# ---------------------------------------------------------------- step d: game mesh
PATCHES = [BLACK, ORANGE, STRAP, COCONUT, GREEN, WHITE, RING, RING_GREY, HULL_DARK, CHROME]
NUT_BONES = ('UpperChest', 'UpperChest', 'Chest', 'Spine')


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
    hair = K['game_hair'](B, G, hair_parts, {'Cape': 6})
    top = B['_strip'](G, rash_guard(b, [M['Boss2_Stripes'], M['Boss2_Black']]))
    shorts = B['_strip'](G, board_shorts(b, [M['Boss2_Stripes'], M['Boss2_Black']]))
    wrap = B['_strip'](G, sarong(b, [M['Boss2_Orange'], M['Boss2_Orange']]))
    strap = B['_strip'](G, bandolier(b, [M['Boss2_Strap'], M['Boss2_Strap']]))
    nuts = [G['accessory'](f'Boss2_Coconut.{i}', f'Game_Coconut.{i}', decimate=0.5) for i in range(1, 5)]
    knot = G['accessory']('Boss2_Knot', 'Game_Knot', decimate=0.5)
    ring = K['low_ring'](B, G)
    G['drop_hidden_skin'](b, [top])
    G['drop_hidden_skin'](b, [shorts])
    G['drop_head_under_cap'](hd)
    for cloth in (top, top, shorts):
        G['tuck_skin'](b, cloth)
    img = bpy.data.images.get('boss2_gear_atlas')
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new('boss2_gear_atlas', B['ATLAS'], B['ATLAS'])
    for o in (top, shorts):
        B['_uv_by_slot'](o, [GREEN, BLACK], keep_slot=0)
        K['stripe_uv'](o, 0)
    B['_uv_by_slot'](wrap, [ORANGE, ORANGE])
    B['_uv_by_slot'](strap, [STRAP, STRAP])
    for o in nuts:
        B['_uv_by_slot'](o, [COCONUT, STRAP])
    B['_uv_by_slot'](knot, [ORANGE])
    for o in ring:                                       # ring slots: ring colour, grey, white, hull, chrome, neon
        B['_uv_by_slot'](o, [RING, RING_GREY, WHITE, HULL_DARK, CHROME, GREEN])
    m_skin = G['toon']('Game_Skin', image=B['_skin_atlas'](G))
    m_hair = G['toon']('Game_Hair', hex_=HAIR)
    m_gear = G['toon']('Game_Gear', image=img)
    for o in (b, hl, hr_):
        G['set_mat'](o, m_skin)
        G['flat_uv'](o, G['SKIN_UV'])
    G['set_mat'](hd, m_skin)
    G['set_mat'](hair, m_hair)
    for o in [top, shorts, wrap, strap, knot] + nuts + ring:
        G['set_mat'](o, m_gear)
    K['paint_stripes'](G, B, img, GREEN, BLACK)
    B['_paint_patches'](G, img)
    G['save_image'](img, os.path.join(B['TEX_DIR'], 'boss2_gear_atlas.png'))
    K['finish_ring']()
    rep = K['game_report'](G)
    B['game_sheet'](os.path.join(RENDERS, 'boss2_game_v1.png'), views=(0, 35, 180), size=(760, 760), ortho=3.1,
                    elev=18.0, aim_z=1.05)
    return rep


# ---------------------------------------------------------------- step e: skinning
def chains():
    return {'Cape': [CENTER + p for p in CAPE]}


def build_skin():
    rigid = {f'Game_Coconut.{i + 1}': bone for i, bone in enumerate(NUT_BONES)}
    rigid['Game_Knot'] = 'Hips'
    return K['skin'](B, chains(), ['Game_Body', 'Game_Top', 'Game_Shorts', 'Game_Sarong', 'Game_Bandolier'], rigid,
                     soft=('Game_Body', 'Game_Top'))


# ---------------------------------------------------------------- step f: intro pose, FBX
def rest_arm(sk, side, x):
    """The arm resting on the tube, as the prefab's resting pose has it."""
    B['_aim'](sk, side + 'UpperArm', (x * 1.0, -0.15, -0.45))
    B['_aim'](sk, side + 'LowerArm', (x * 0.8, -0.55, -0.12))
    B['_aim'](sk, side + 'Hand', (x * 0.7, -0.65, -0.25))


def intro_pose():
    """'Ha! Catch this!': leaning back in a big laugh, right arm flexed up in a fist, left arm easy on the tube."""
    sk = bpy.data.objects['Boss2Skeleton']
    B['rest_pose'](sk)
    B['_turn'](sk, 'Spine', 'Z', -8)
    B['_turn'](sk, 'Chest', 'X', -9)                     # chest up and back
    B['_aim'](sk, 'RightUpperArm', (-0.88, -0.12, 0.30))
    B['_aim'](sk, 'RightLowerArm', (-0.12, -0.14, 1.0))
    B['_aim'](sk, 'RightHand', (0.05, -0.10, 1.0))
    B['curl']('Right', ('Index', 'Middle', 'Ring', 'Little'), (80, 90, 70), sk)
    B['curl']('Right', ('Thumb',), (30, 40, 30), sk)
    rest_arm(sk, 'Left', 1.0)
    B['_turn'](sk, 'Head', 'X', -13)                     # head thrown back, laughing
    B['_turn'](sk, 'Head', 'Y', -6)
    B['_turn'](sk, 'Cape1', 'X', 6)                      # the cape swings out behind her
    B['_turn'](sk, 'Cape3', 'X', 5)
    return sk


def build_export():
    intro_pose()
    B['game_shot'](os.path.join(RENDERS, 'boss2_intro_v1.png'), (-1.5, -4.3, 1.85), (0.0, 0.0, 1.22), lens=62,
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
    print('BOSS2 ' + step + ' ' + json.dumps(rep, indent=1, default=str))
