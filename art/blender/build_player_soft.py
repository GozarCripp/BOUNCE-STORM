"""Soft-body step 1 (art): fat-layer guide, softness map and the 9 soft bones of the player.

Plan and reasons: reports/Jiggle physics research.md ("Your fat layer idea", "What it takes on our characters").

Run in background Blender on player.blend, from the repo root:
    blender --background art/blender/player.blend --python art/blender/build_player_soft.py -- [--save] [--regen]
  --save   write player.blend (without it nothing is saved; the renders are still written)
  --regen  rebuild Player_FatLayer from AREAS even if one exists (throws away hand sculpting on it)

What it does, in order:
  1. Player_FatLayer (collection Guides, never rendered, never exported): a copy of the preview body pushed inward,
     a lot where the body is soft and not at all at knees, elbows, shins, hands and ribs. Sculpt THIS mesh to make
     an area softer (push it deeper) or firmer (pull it back to the skin), then run the script again.
  2. Softness map: the gap between skin and fat layer at every point, stored on the preview body as the float
     attribute `softness_mm`.
  3. Nine end bones on PlayerSkeleton (69 in all): SoftThighL/R, SoftCalfL/R, SoftHipL/R, SoftArmL/R, SoftBelly.
     Each sits on its parent's axis at the middle of its area and points out of the body the way the area faces
     (bone Y = outward, bone Z = along the limb). Nothing hangs below them.
  4. Weights: soft bone weight = PEAK x gap / the area's full depth, taken evenly from the bones already there.
     Painted on the preview body, then carried to the preview clothes and to Game_Body / Game_Outfit at the nearest
     point of the body, so skin and swimwear move together. Game meshes keep 4 bones a point, soft bones first.
  5. Checks and renders: limit poses (every soft bone at its largest shift) with numbers for stretch and for
     cloth moving against skin; a softness sheet.

Reruns are safe: old Soft* weights are taken out before the new ones go in.
Run it again after build_player_rig.rebuild() or build_player_game.skin(): both wipe the soft bones' weights.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.normpath(os.path.join(HERE, '..', 'renders'))
SKELETON, BODY, FAT = 'PlayerSkeleton', 'PlayerBlockout_Fused', 'Player_FatLayer'
PREVIEW_CLOTHES = ('Player_Top', 'Player_Shorts')
GAME = ('Game_Body', 'Game_Outfit')
PEAK = 0.70                 # a soft bone never owns a point: 70% where the fat layer is at full depth
MAX_INFLUENCES = 4
BONE_LEN = 0.06

# Soft areas. `on` = parent bone and the stretch of it the area covers (0 = bone head, 1 = tail), or `seg` = two
# points in metres for areas that follow no single bone. `face` = the way the area bulges (Blender: +X her left,
# +Y her back, +Z up); `wrap` = how much of the depth the opposite side keeps (1 = all around, 0 = one side only).
# depth_mm = fat thickness at the middle; reach = how far from the axis the area can claim skin;
# limit_mm = largest shift the code session should allow (the report's starting values).
AREAS = [
    dict(name='SoftThigh', parent='{S}UpperLeg', on=(0.10, 0.90), face=(0.0, 1.0, 0.0), wrap=0.60, depth_mm=12,
         reach=0.115, limit_mm=10),
    dict(name='SoftCalf', parent='{S}LowerLeg', on=(0.04, 0.62), face=(0.0, 1.0, 0.0), wrap=0.0, depth_mm=8,
         reach=0.085, limit_mm=5),
    dict(name='SoftHip', parent='Hips', seg=((0.085, 0.035, 0.79), (0.085, 0.035, 0.97)), face=(0.85, 0.53, 0.0),
         wrap=0.0, depth_mm=10, reach=0.15, limit_mm=8),
    dict(name='SoftArm', parent='{S}UpperArm', on=(0.14, 0.86), face=(0.0, 0.45, -0.89), wrap=0.30, depth_mm=7,
         reach=0.075, limit_mm=6),
    dict(name='SoftBelly', parent='Spine', seg=((0.0, 0.0, 0.925), (0.0, 0.0, 1.075)), face=(0.0, -1.0, 0.0),
         wrap=0.0, depth_mm=7, reach=0.13, limit_mm=6, centre=True),
]
HUES = {'SoftThigh': (1.0, 0.35, 0.2), 'SoftCalf': (1.0, 0.8, 0.1), 'SoftHip': (0.9, 0.2, 0.8),
        'SoftArm': (0.2, 0.8, 0.3), 'SoftBelly': (0.2, 0.6, 1.0)}


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def areas():
    """AREAS resolved for both sides: name, parent, a, b (axis ends, world), face, the rest of the spec."""
    bones = bpy.data.objects[SKELETON].data.bones
    mw = bpy.data.objects[SKELETON].matrix_world
    out = []
    for spec in AREAS:
        for side, S, sx in (('L', 'Left', 1.0), ('R', 'Right', -1.0)):
            if spec.get('centre') and side == 'R':
                continue
            parent = spec['parent'].replace('{S}', S)
            if 'on' in spec:
                h, t = mw @ bones[parent].head_local, mw @ bones[parent].tail_local
                a, b = h.lerp(t, spec['on'][0]), h.lerp(t, spec['on'][1])
            else:
                a, b = (Vector((p[0] * sx, p[1], p[2])) for p in spec['seg'])
            f = Vector(spec['face'])
            f.x *= sx
            out.append(dict(spec, name=spec['name'] + ('' if spec.get('centre') else side), parent=parent,
                            a=a, b=b, face=f.normalized(), kind=spec['name']))
    return out


def fall(ar, p):
    """0..1: how much of the area's depth point p gets."""
    ab = ar['b'] - ar['a']
    t = (p - ar['a']).dot(ab) / ab.length_squared
    if t <= 0.0 or t >= 1.0:
        return 0.0
    r = p - (ar['a'] + ab * t)
    d = r.length
    if d >= ar['reach']:
        return 0.0
    along = smooth(t / 0.32) * smooth((1.0 - t) / 0.32)
    side = smooth((r.dot(ar['face']) / d + 0.25) / 1.25) if d > 1e-6 else 1.0
    around = ar['wrap'] + (1.0 - ar['wrap']) * side
    if ar.get('centre'):
        pass
    elif 'seg' in ar and p.x * ar['face'].x < 0:          # hips: fade out across the body's middle line
        around *= smooth(1.0 - abs(p.x) / 0.03)
    return along * around * (1.0 - smooth((d / ar['reach'] - 0.8) / 0.2))


# ---------------------------------------------------------------- 1, 2: fat layer and softness map
def guides():
    c = bpy.data.collections.get('Guides')
    if c is None:
        c = bpy.data.collections.new('Guides')
        bpy.context.scene.collection.children.link(c)
    c.hide_render = True
    return c


def fat_layer(regen=False):
    body = bpy.data.objects[BODY]
    old = bpy.data.objects.get(FAT)
    if old and not regen and len(old.data.vertices) == len(body.data.vertices):
        return old, False
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    AR = areas()
    me = body.data.copy()
    me.name = FAT
    for v in me.vertices:
        p = body.matrix_world @ v.co
        depth = max(a['depth_mm'] * fall(a, p) for a in AR) / 1000.0
        v.co = v.co - v.normal * depth
    me.materials.clear()
    ob = bpy.data.objects.new(FAT, me)
    guides().objects.link(ob)
    ob.matrix_world = body.matrix_world.copy()
    ob.hide_render = True
    ob.hide_viewport = True
    ob.display_type = 'WIRE'
    return ob, True


def softness_map():
    """Measure skin-to-fat gap per body point (mm) and store it as `softness_mm`."""
    body, fat = bpy.data.objects[BODY], bpy.data.objects[FAT]
    gap = [(v.co - f.co).length * 1000.0 for v, f in zip(body.data.vertices, fat.data.vertices)]
    at = body.data.attributes.get('softness_mm') or body.data.attributes.new('softness_mm', 'FLOAT', 'POINT')
    at.data.foreach_set('value', gap)
    return gap


# ---------------------------------------------------------------- 3: bones
def soft_bones():
    sk = bpy.data.objects[SKELETON]
    AR = areas()
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    sk.hide_set(False)
    bpy.context.view_layer.objects.active = sk
    sk.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = sk.data.edit_bones
    inv = sk.matrix_world.inverted()
    for ar in AR:
        b = eb.get(ar['name']) or eb.new(ar['name'])
        mid = (ar['a'] + ar['b']) * 0.5
        b.head = inv @ mid
        b.tail = inv @ (mid + ar['face'] * BONE_LEN)
        b.align_roll(inv.to_3x3() @ (ar['b'] - ar['a']))
        b.parent = eb[ar['parent']]
        b.use_connect = False
        b.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT')
    return [a['name'] for a in AR]


# ---------------------------------------------------------------- 4: weights
def read_weights(ob):
    idx = {g.index: g.name for g in ob.vertex_groups}
    return [{idx[g.group]: g.weight for g in v.groups if g.weight > 0} for v in ob.data.vertices]


def write_weights(ob, per_vert):
    ob.vertex_groups.clear()
    groups = {}
    for i, w in enumerate(per_vert):
        for n, x in w.items():
            if x > 1e-4:
                g = groups.get(n) or groups.setdefault(n, ob.vertex_groups.new(name=n))
                g.add([i], x, 'REPLACE')


def is_soft(n):
    return n.startswith('Soft')


def blend(base, soft, limit=None):
    """Old weights (any old Soft* dropped, rest normalised) give way evenly to the new soft weights."""
    w = {n: x for n, x in base.items() if not is_soft(n)}
    tot = sum(w.values()) or 1.0
    s = {n: x for n, x in soft.items() if x > 0.004}
    room = 1.0 - sum(s.values())
    w = {n: x / tot * room for n, x in w.items()}
    if limit:
        keep = sorted(s.items(), key=lambda kv: -kv[1])[:limit - 1]
        rest = sorted(w.items(), key=lambda kv: -kv[1])[:limit - len(keep)]
        rt = sum(x for _, x in rest) or 1.0
        room = 1.0 - sum(x for _, x in keep)
        w = {n: x / rt * room for n, x in rest}
        s = dict(keep)
    w.update(s)
    return w


def body_soft_weights(gap):
    """Per body point: {soft bone: weight} from the measured gap, shared between areas by their own falloff."""
    body = bpy.data.objects[BODY]
    AR = areas()
    out = []
    for v, g in zip(body.data.vertices, gap):
        if g < 0.05:
            out.append({})
            continue
        p = body.matrix_world @ v.co
        share = {a['name']: a['depth_mm'] * fall(a, p) for a in AR}
        share = {n: x for n, x in share.items() if x > 0}
        tot = sum(share.values())
        if not tot:
            out.append({})                              # sculpted outside every area: nobody to move it
            continue
        depth = {a['name']: a['depth_mm'] for a in AR}
        out.append({n: PEAK * min(1.0, g / depth[n]) * x / tot for n, x in share.items()})
    return out


def paint(gap):
    body = bpy.data.objects[BODY]
    soft = body_soft_weights(gap)
    write_weights(body, [blend(b, s) for b, s in zip(read_weights(body), soft)])
    cos = [body.matrix_world @ v.co for v in body.data.vertices]
    polys = [list(p.vertices) for p in body.data.polygons]
    tree = BVHTree.FromPolygons(cos, polys)
    rep = {}
    for name in PREVIEW_CLOTHES + GAME:
        ob = bpy.data.objects[name]
        new = []
        for v, base in zip(ob.data.vertices, read_weights(ob)):
            loc, _, fi, _ = tree.find_nearest(ob.matrix_world @ v.co)
            vids = polys[fi]
            s = {}
            for k, bw in zip(vids, poly_3d_calc([cos[k] for k in vids], loc)):
                for n, x in soft[k].items():
                    s[n] = s.get(n, 0.0) + x * bw
            new.append(blend(base, s, MAX_INFLUENCES if name in GAME else None))
        write_weights(ob, new)
        peak = {}
        for w in new:
            for n, x in w.items():
                if is_soft(n):
                    peak[n] = max(peak.get(n, 0.0), x)
        rep[name] = {'soft_points': sum(1 for w in new if any(is_soft(n) for n in w)),
                     'max_influences': max(len(w) for w in new),
                     'peak': {n: round(x, 2) for n, x in sorted(peak.items())}}
    return rep


# ---------------------------------------------------------------- 5: checks and renders
def push(scale=1.0, way='out'):
    """Pose every soft bone at `scale` x its limit: 'out' of the body, 'in' (half the limit, the tighter side),
    'down' (toward the ground), or 'rest'."""
    sk = bpy.data.objects[SKELETON]
    for ar in areas():
        pb = sk.pose.bones[ar['name']]
        d = {'out': ar['face'], 'in': ar['face'] * -0.5, 'down': Vector((0, 0, -1)), 'rest': Vector()}[way]
        world = d * (ar['limit_mm'] / 1000.0 * scale)
        pb.location = pb.bone.matrix_local.to_3x3().inverted() @ (sk.matrix_world.to_3x3().inverted() @ world)
    bpy.context.view_layer.update()


def posed(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]


def measure():
    """Stretch of the game body's edges and cloth-against-skin slip, per limit pose (game meshes, armature only)."""
    body, cloth = bpy.data.objects['Game_Body'], bpy.data.objects['Game_Outfit']
    push(way='rest')
    b0, c0 = posed(body), posed(cloth)
    kd = KDTree(len(b0))
    for i, p in enumerate(b0):
        kd.insert(p, i)
    kd.balance()
    pairs = [(i, kd.find(p)) for i, p in enumerate(c0)]
    pairs = [(i, j) for i, (_, j, d) in pairs if d < 0.012]
    edges = [tuple(e.vertices) for e in body.data.edges]
    rep = {'cloth_points_near_skin': len(pairs)}
    for way, scale in (('out', 1.0), ('in', 1.0), ('down', 1.0), ('out', 3.0)):
        push(scale, way)
        b1, c1 = posed(body), posed(cloth)
        stretch = max(abs((b1[a] - b1[b]).length / max((b0[a] - b0[b]).length, 1e-6) - 1.0) for a, b in edges)
        slip = max(((c1[i] - c0[i]) - (b1[j] - b0[j])).length for i, j in pairs)
        move = max((p1 - p0).length for p0, p1 in zip(b0, b1))
        rep[f'{way} x{scale:g}'] = {'skin_moves_mm': round(move * 1000, 1), 'edge_stretch_pct': round(stretch * 100, 1),
                                    'cloth_slip_mm': round(slip * 1000, 2)}
    push(way='rest')
    return rep


def _ns(name):
    ns = {'__file__': os.path.join(HERE, name)}
    exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    return ns


def _backdrop(rgb=(0.62, 0.80, 0.90)):
    """Plain sky-blue world for the sheets (set after any save, so it never reaches player.blend)."""
    w = bpy.data.worlds.new('SoftSheet')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = rgb + (1.0,)
    bpy.context.scene.world = w


def _stack(rows, path, K):
    import numpy as np
    tmp = bpy.app.tempdir
    parts = []
    for label, img in reversed(rows):                   # image arrays are bottom-up: first row ends on top
        parts.append(img)
        parts.append(K['_label'](label, (img.shape[1], 44), tmp))
    K['_save'](np.concatenate(parts, axis=0), path)
    return path


def render_limits(version=1):
    K, G, R = _ns('anim_kit.py'), _ns('build_player_game.py'), _ns('build_player_rig.py')
    G['show_game'](True)
    tmp = os.path.join(bpy.app.tempdir, 'soft_row.png')
    rows = []
    for label, way, scale in (
            ('rest', 'rest', 1.0),
            ('every soft bone at its limit, outward (thighs 10 mm, hips 8, belly 6, arms 6, calves 5)', 'out', 1.0),
            ('at the inward limit (half as far)', 'in', 1.0),
            ('at the limit, downward', 'down', 1.0),
            ('stress test only: 3x the outward limit, never reached in the game', 'out', 3.0)):
        push(scale, way)
        R['orbit_sheet'](tmp, views=(0, 180, 90, 35), center=(0, 0, 0.80), ortho=1.75, size=(520, 760))
        rows.append((label, K['_load'](tmp)))
    push(way='rest')
    G['show_game'](False)
    return _stack(rows, os.path.join(RENDERS, f'player_soft_limits_v{version}.png'), K)


def render_map(gap, version=1):
    """Row 1: softness (fat depth, dark blue 0 mm to yellow 12 mm). Row 2: which soft bone holds each point."""
    K, R = _ns('anim_kit.py'), _ns('build_player_rig.py')
    body = bpy.data.objects[BODY]
    me = body.data.copy()
    ob = bpy.data.objects.new('SoftView', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = body.matrix_world.copy()
    m = bpy.data.materials.new('SoftView')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    at = nt.nodes.new('ShaderNodeAttribute')
    at.attribute_name = 'soft_view'
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(at.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    me.materials.clear()
    me.materials.append(m)
    col = me.color_attributes.new('soft_view', 'FLOAT_COLOR', 'POINT')
    hidden = {o: o.hide_render for o in bpy.data.objects}
    for o in bpy.data.objects:
        o.hide_render = o is not ob and o.type == 'MESH'
    weights = read_weights(body)
    kind = {a['name']: a['kind'] for a in areas()}
    tmp = os.path.join(bpy.app.tempdir, 'soft_row.png')
    rows = []

    def heat(g):
        t = min(1.0, g / 12.0)
        lo, mid, hi = (0.05, 0.08, 0.30), (0.95, 0.25, 0.35), (1.0, 0.95, 0.3)
        a, b, u = (lo, mid, t * 2) if t < 0.5 else (mid, hi, t * 2 - 1)
        return tuple(a[k] + (b[k] - a[k]) * u for k in range(3)) + (1.0,)

    def owner(w):
        c = [0.16, 0.17, 0.22]
        for n, x in w.items():
            if is_soft(n):
                h = HUES[kind[n]]
                for k in range(3):
                    c[k] += (h[k] - 0.16) * x / PEAK
        return tuple(min(1.0, x) for x in c) + (1.0,)

    for label, colours in (
            ('softness map: fat depth under the skin, dark = firm (0 mm), yellow = softest (12 mm)',
             [heat(g) for g in gap]),
            ('soft bones: thighs orange, calves yellow, hips pink, belly blue, upper arms green; brighter = stronger pull',
             [owner(w) for w in weights])):
        col.data.foreach_set('color', [x for c in colours for x in c])
        R['orbit_sheet'](tmp, views=(0, 180, 90, 35), center=(0, 0, 0.80), ortho=1.75, size=(520, 760))
        rows.append((label, K['_load'](tmp)))
    for o, h in hidden.items():
        o.hide_render = h
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(me)
    bpy.data.materials.remove(m)
    return _stack(rows, os.path.join(RENDERS, f'player_softness_map_v{version}.png'), K)


def build(regen=False, save=False, version=1):
    fat, made = fat_layer(regen)
    gap = softness_map()
    names = soft_bones()
    rep = {'fat_layer': 'built from AREAS' if made else 'kept (sculpted layer)', 'max_gap_mm': round(max(gap), 1),
           'soft_body_points': sum(1 for g in gap if g > 0.05), 'bones': len(bpy.data.objects[SKELETON].data.bones),
           'soft_bones': names, 'weights': paint(gap), 'limits': measure()}
    if save:
        bpy.ops.wm.save_mainfile()
    _backdrop()
    rep['renders'] = [render_map(gap, version), render_limits(version)]
    return rep


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    import json
    print('SOFT ' + json.dumps(build(regen='--regen' in args, save='--save' in args), indent=1))
