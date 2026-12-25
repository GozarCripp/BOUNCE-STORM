"""Soft-body step for Boss 1: her 2 upper-arm soft bones (SoftArmL, SoftArmR; 66 bones in all).

She sits in her ring up to the chest and has no lower legs, so the player's other seven soft bones would be hidden.
The area, depth, 70% peak and bone placement are the player's (build_player_soft.py, AREAS 'SoftArm'), so both
characters answer the same spring settings.

Run in background Blender on boss1.blend, from the repo root:
    blender --background art/blender/boss1.blend --python art/blender/build_boss1_soft.py -- [--save] [--export]
  --save    write boss1.blend
  --export  also write Boss1.fbx (build_boss1.export_fbx)

Weights go on Game_Body, Game_Suit and Game_Coat at the nearest point of the body, so the sleeve moves with the arm.
The epaulettes stay rigid. Run it again after build_boss1.skin_game(), which rebuilds the skeleton and weights.
"""
import json
import os
import sys

import bpy
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.normpath(os.path.join(HERE, '..', 'renders'))
MESHES = ('Game_Body', 'Game_Suit', 'Game_Coat')


def _ns(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


def soft_kit():
    S = _ns('build_player_soft.py')
    S['SKELETON'] = 'Boss1Skeleton'
    S['AREAS'] = [a for a in S['AREAS'] if a['name'] == 'SoftArm']
    return S


def paint(S):
    body = bpy.data.objects['PlayerBlockout_Fused']          # the shared base body her weights were taken from
    cos = [body.matrix_world @ v.co for v in body.data.vertices]
    tree = BVHTree.FromPolygons(cos, [list(p.vertices) for p in body.data.polygons])
    AR = S['areas']()
    rep = {}
    for name in MESHES:
        ob = bpy.data.objects[name]
        new = []
        for v, base in zip(ob.data.vertices, S['read_weights'](ob)):
            loc = tree.find_nearest(ob.matrix_world @ v.co)[0]
            soft = {a['name']: S['PEAK'] * S['fall'](a, loc) for a in AR}
            new.append(S['blend'](base, soft, S['MAX_INFLUENCES']))
        S['write_weights'](ob, new)
        rep[name] = {'soft_points': sum(1 for w in new if any(S['is_soft'](n) for n in w)),
                     'max_influences': max(len(w) for w in new),
                     'peak': round(max([x for w in new for n, x in w.items() if S['is_soft'](n)] or [0.0]), 2)}
    return rep


def measure(S):
    """Edge stretch on her skin and sleeve-against-skin slip at the limit poses."""
    body = bpy.data.objects['Game_Body']
    cloth = [bpy.data.objects[n] for n in MESHES[1:]]
    S['push'](way='rest')
    b0 = S['posed'](body)
    c0 = [p for o in cloth for p in S['posed'](o)]
    kd = KDTree(len(b0))
    for i, p in enumerate(b0):
        kd.insert(p, i)
    kd.balance()
    pairs = [(i, kd.find(p)) for i, p in enumerate(c0)]
    pairs = [(i, j) for i, (_, j, d) in pairs if d < 0.012]
    edges = [tuple(e.vertices) for e in body.data.edges]
    rep = {'cloth_points_near_skin': len(pairs)}
    for way, scale in (('out', 1.0), ('in', 1.0), ('down', 1.0), ('out', 3.0)):
        S['push'](scale, way)
        b1 = S['posed'](body)
        c1 = [p for o in cloth for p in S['posed'](o)]
        rep[f'{way} x{scale:g}'] = {
            'skin_moves_mm': round(max((q - p).length for p, q in zip(b0, b1)) * 1000, 1),
            'edge_stretch_pct': round(max(abs((b1[a] - b1[b]).length / max((b0[a] - b0[b]).length, 1e-6) - 1.0)
                                          for a, b in edges) * 100, 1),
            'cloth_slip_mm': round(max(((c1[i] - c0[i]) - (b1[j] - b0[j])).length for i, j in pairs) * 1000, 2)
            if pairs else 0.0}
    S['push'](way='rest')
    return rep


def render(S, version=1):
    """Arms out (rest pose of the skeleton), front and back, at rest, at the limit and at 3x."""
    import numpy as np
    B, K = _ns('build_boss1.py'), _ns('anim_kit.py')
    B['rest_pose']()
    tmp = bpy.app.tempdir
    rows = []
    for label, way, scale in (('rest', 'rest', 1.0),
                              ('both arm bones at the limit, outward (6 mm)', 'out', 1.0),
                              ('at the limit, downward', 'down', 1.0),
                              ('stress test only: 3x the limit, never reached in the game', 'out', 3.0)):
        S['push'](scale, way)
        tiles = []
        for k, cam in enumerate(((0.0, -3.2, 1.3), (0.0, 3.2, 1.3), (-2.2, -2.4, 1.0))):
            p = B['game_shot'](os.path.join(tmp, f'boss_soft_{k}.png'), cam, (0.0, 0.0, 1.22), lens=85,
                               size=(620, 420))
            tiles.append(K['_load'](p))
        rows.append((label, np.concatenate(tiles, axis=1)))
    S['push'](way='rest')
    return S['_stack'](rows, os.path.join(RENDERS, f'boss1_soft_limits_v{version}.png'), K)


def build(save=False, export=False):
    S = soft_kit()
    names = S['soft_bones']()
    sk = bpy.data.objects['Boss1Skeleton']
    rep = {'bones': len(sk.data.bones), 'soft_bones': names, 'weights': paint(S), 'limits': measure(S)}
    if save:
        bpy.ops.wm.save_mainfile()
    if export:
        rep['export'] = _ns('build_boss1.py')['export_fbx']()
    rep['render'] = render(S)
    return rep


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    print('SOFT ' + json.dumps(build(save='--save' in args, export='--export' in args), indent=1))
