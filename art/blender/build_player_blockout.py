# Player body blockout: an athletic ~6-heads-tall mannequin in T-pose, built with a Skin modifier.
# Run inside Blender: ns = {}; exec(open(r"...\build_player_blockout.py").read(), ns); ns['build']()
# Proportions follow art/ART_BIBLE.md (5.5-6.5 heads, athletic). 1 unit = 1 m, feet on z = 0, facing -Y.
# This is a proportion study, not the final mesh: it is replaced by proper topology in later steps.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else \
    r'C:\Users\david\OneDrive\Desktop\BOUNCESTORM\art\blender'

H_TOTAL = 1.62          # standing height in metres
HEADS = 6.0             # heads tall
HU = H_TOTAL / HEADS    # one head unit (0.27 m)


def helpers():
    ns = {}
    exec(open(os.path.join(HERE, 'build_pickups.py'), encoding='utf-8').read(), ns)
    return ns


# (name, position, (radius_x, radius_y)) ; L side is +X; mirrored for R.
SPINE = [
    ('pelvis', (0, 0.018, 0.86), (0.136, 0.112)),
    ('waist', (0, 0.004, 1.00), (0.105, 0.083)),
    ('ribs', (0, -0.012, 1.12), (0.127, 0.098)),
    ('upchest', (0, 0.004, 1.235), (0.132, 0.089)),
    ('neck_base', (0, 0.012, 1.280), (0.052, 0.050)),
    ('neck', (0, 0.018, 1.335), (0.033, 0.037)),
    ('neck_top', (0, 0.020, 1.400), (0.031, 0.036)),
]
LEG = [  # from the hip socket down to the toe
    ('hip', (0.094, 0.012, 0.83), (0.100, 0.106)),
    ('thigh', (0.094, 0.0, 0.67), (0.089, 0.093)),
    ('knee', (0.088, -0.006, 0.45), (0.057, 0.061)),
    ('calf', (0.086, 0.018, 0.32), (0.063, 0.070)),
    ('ankle', (0.083, 0.012, 0.075), (0.033, 0.036)),
    ('heel', (0.082, 0.038, 0.035), (0.033, 0.033)),
    ('toe', (0.086, -0.125, 0.024), (0.038, 0.022)),
]
ARM = [  # T-pose, from the collarbone out to the fingertips
    ('clav', (0.088, 0.006, 1.258), (0.062, 0.058)),
    ('shoulder', (0.185, 0.010, 1.252), (0.071, 0.068)),
    ('bicep', (0.292, 0.010, 1.250), (0.053, 0.056)),
    ('elbow', (0.412, 0.010, 1.250), (0.040, 0.042)),
    ('forearm', (0.490, 0.010, 1.250), (0.044, 0.040)),
    ('wrist', (0.630, 0.010, 1.250), (0.026, 0.022)),
    ('palm', (0.690, 0.010, 1.250), (0.040, 0.016)),
    ('fingers', (0.785, 0.010, 1.250), (0.030, 0.012)),
]


def skin_body():
    me = bpy.data.meshes.new('PlayerBlockout_Body')
    bm = bmesh.new()
    verts, radii = {}, {}

    def add(name, pos, rad):
        verts[name] = bm.verts.new(pos)
        radii[name] = rad

    for n, p, r in SPINE:
        add(n, p, r)
    for side, sx in (('L', 1), ('R', -1)):
        for n, p, r in LEG:
            add(f'{n}.{side}', (p[0] * sx, p[1], p[2]), r)
        for n, p, r in ARM:
            add(f'{n}.{side}', (p[0] * sx, p[1], p[2]), r)
    chain = [n for n, _, _ in SPINE]
    for a, b in zip(chain, chain[1:]):
        bm.edges.new((verts[a], verts[b]))
    for side in ('L', 'R'):
        bm.edges.new((verts['pelvis'], verts[f'hip.{side}']))
        leg = [f'{n}.{side}' for n, _, _ in LEG]
        for a, b in zip(leg[:5], leg[1:5]):          # hip..ankle
            bm.edges.new((verts[a], verts[b]))
        bm.edges.new((verts[f'ankle.{side}'], verts[f'heel.{side}']))
        bm.edges.new((verts[f'ankle.{side}'], verts[f'toe.{side}']))
        bm.edges.new((verts['upchest'], verts[f'clav.{side}']))
        arm = [f'{n}.{side}' for n, _, _ in ARM]
        for a, b in zip(arm, arm[1:]):
            bm.edges.new((verts[a], verts[b]))
    order = list(verts.keys())
    bm.verts.index_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('PlayerBlockout_Body', me)
    bpy.context.scene.collection.objects.link(ob)
    sk = ob.modifiers.new('Skin', 'SKIN')
    sk.branch_smoothing = 0.6
    sk.use_smooth_shade = True
    sd = me.skin_vertices[0].data
    for i, n in enumerate(order):
        sd[i].radius = radii[n]
        sd[i].use_root = (n == 'pelvis')
    sub = ob.modifiers.new('Subsurf', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return ob


def ellipsoid(name, center, size, segs=24, rings=16):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((*size, 1)), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = center
    return ob


def head():
    # anime head: slightly wider cranium, narrow tapered jaw, chin forward. Head unit HU tall.
    top = H_TOTAL
    cz = top - HU * 0.47
    ob = ellipsoid('PlayerBlockout_Head', (0, 0.005, cz), (HU * 0.36, HU * 0.42, HU * 0.50), 32, 20)
    me = ob.data
    for v in me.vertices:
        z = v.co.z / (HU * 0.5)               # -1 (chin) .. 1 (crown)
        if z < 0.15:                           # taper the jaw towards a soft V
            t = (0.15 - z) / 1.15
            v.co.x *= 1.0 - 0.38 * t ** 1.3
            v.co.y *= 1.0 - 0.22 * t
            if v.co.y < 0:
                v.co.y -= 0.012 * t            # chin slightly forward
        if z > 0.2 and v.co.y > 0:             # fuller back of the skull
            v.co.y *= 1.06
    me.update()
    return ob


def chest():
    # modest athletic bust volume, set wide and high on the ribcage
    parts = []
    for sx in (1, -1):
        parts.append(ellipsoid(f'PlayerBlockout_Bust.{"L" if sx > 0 else "R"}',
                               (0.060 * sx, -0.078, 1.146), (0.060, 0.047, 0.055), 16, 10))
    return parts


def glutes():
    return [ellipsoid(f'PlayerBlockout_Glute.{"L" if sx > 0 else "R"}',
                      (0.056 * sx, 0.060, 0.835), (0.070, 0.062, 0.100), 16, 10) for sx in (1, -1)]


def fuse(parts, clay, out, voxel=0.0075):
    """Bake every part, join, voxel-remesh into one watertight surface, then relax it."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for ob in parts:
        md = ob.modifiers.get('PREVIEW_Outline')
        if md:
            md.show_viewport = False
    dg.update()
    for ob in parts:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(ob.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('PlayerBlockout_Fused')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('PlayerBlockout_Fused', me)
    bpy.context.scene.collection.objects.link(ob)
    for p in parts:
        m = p.data
        bpy.data.objects.remove(p)
        if m.users == 0:
            bpy.data.meshes.remove(m)
    me.remesh_voxel_size = voxel
    me.use_remesh_fix_poles = True
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.voxel_remesh()
    sm = ob.modifiers.new('Relax', 'CORRECTIVE_SMOOTH')
    sm.factor, sm.iterations, sm.use_only_smooth = 0.5, 6, True
    sm.smooth_type = 'LENGTH_WEIGHTED'
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(clay)
    ob.data.materials.append(out)
    md = ob.modifiers.new('PREVIEW_Outline', 'SOLIDIFY')
    md.thickness, md.offset, md.use_flip_normals, md.material_offset = 0.008, 1, True, 10
    return ob


def head_scale(h):
    """Head-unit ruler beside the figure: a bar per head with a number."""
    objs = []
    mat = h['toon_mat']('Blockout_Ruler', '#8A5CFF')
    for i in range(int(HEADS) + 1):
        z = i * HU
        me = bpy.data.meshes.new(f'Ruler_{i}')
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.transform(bm, matrix=Matrix.Diagonal((0.16, 0.01, 0.006, 1)), verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new(f'Ruler_{i}', me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (-1.05, 0, z)
        objs.append(ob)
        if i < HEADS:
            cu = bpy.data.curves.new(f'RulerNum_{i}', 'FONT')
            cu.body = str(int(HEADS) - i)
            cu.size = 0.09
            cu.align_x, cu.align_y = 'CENTER', 'CENTER'
            t = bpy.data.objects.new(f'RulerNum_{i}', cu)
            t.data.materials.append(mat)
            bpy.context.scene.collection.objects.link(t)
            t.location = (-1.05, 0, z + HU / 2)
            t.rotation_euler = (math.radians(90), 0, 0)
            objs.append(t)
    return objs


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)


def build(include_head=True, body_hex='#D9CFE6'):
    h = helpers()
    clear_scene()
    clay = h['toon_mat']('Blockout_Clay' if body_hex == '#D9CFE6' else 'Player_Skin', body_hex)
    out = h['outline_mat']()
    body = skin_body()
    bust = chest()
    parts = [body] + ([head()] if include_head else []) + bust + glutes()
    fused = fuse(parts, clay, out)
    # group under an empty so the whole figure can be duplicated for turnarounds
    root = bpy.data.objects.new('PlayerBlockout', None)
    bpy.context.scene.collection.objects.link(root)
    fused.parent = root
    head_scale(h)
    return {"object": fused.name, "faces": len(fused.data.polygons), "height_m": H_TOTAL, "head_unit_m": round(HU, 3)}


def turnaround(path, sun_rot=(55, 0, -75)):
    """Front / side / back toon render of the blockout with the head ruler, orthographic."""
    sc = bpy.context.scene
    root = bpy.data.objects['PlayerBlockout']
    for o in list(bpy.data.objects):
        if o.name.startswith(('PlayerBlockout_Side', 'PlayerBlockout_Back', 'Sun', 'Cam')) or \
                (o.parent and o.parent.name.startswith(('PlayerBlockout_Side', 'PlayerBlockout_Back'))):
            bpy.data.objects.remove(o, do_unlink=True)

    def dup(rotz, x, name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in [root] + list(root.children):
            o.select_set(True)
        bpy.context.view_layer.objects.active = root
        bpy.ops.object.duplicate(linked=True)
        new = [o for o in bpy.context.selected_objects if o.parent is None][0]
        new.location, new.rotation_euler, new.name = (x, 0, 0), (0, 0, math.radians(rotz)), name

    dup(90, 1.3, 'PlayerBlockout_Side')
    dup(180, 2.62, 'PlayerBlockout_Back')
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 4
    sun.data.angle = 0.0
    sun.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    w = sc.world or bpy.data.worlds.new('World')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new('ShaderNodeOutputWorld')
    sky = nt.nodes.new('ShaderNodeBackground')
    sky.inputs[0].default_value = (0.06, 0.38, 0.62, 1)
    fill = nt.nodes.new('ShaderNodeBackground')
    fill.inputs[0].default_value = (0.12, 0.12, 0.14, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(fill.outputs[0], mix.inputs[1])
    nt.links.new(sky.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out_n.inputs[0])
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.6
    cam.location, cam.rotation_euler = (0.8, -6, 0.82), (math.radians(90), 0, 0)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1800, 820
    sc.view_settings.view_transform = 'Standard'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
