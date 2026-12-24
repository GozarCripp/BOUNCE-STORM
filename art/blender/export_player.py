"""Rig 4c: export the game mesh and PlayerSkeleton as one FBX for Unity.

Run inside Blender (player.blend):
    ns = {'__file__': r'...\\export_player.py'}; exec(open(ns['__file__'], encoding='utf-8').read(), ns)
    ns['export']()

What goes out:
  * PlayerSkeleton (69 bones: 60 with Unity HumanBodyBones names, root Hips, plus 9 Soft* end bones), rest pose (T-pose)
  * one skinned mesh "Player" (all Game_* parts joined, 3 materials: Game_Skin, Game_Hair, Game_Outfit)
  * no animation, no leaf bones, no Rigify control rig
Textures are copied next to the FBX in Textures/ so Unity finds them by name.
"""
import os
import shutil

import bpy

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT_DIR = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Characters', 'Player')
FBX = os.path.join(OUT_DIR, 'Player.fbx')
TEXTURES = ('player_skin_atlas.png', 'player_outfit_atlas.png')
SKELETON = 'PlayerSkeleton'
MAX_INFLUENCES = 4


def joined_mesh():
    """Copy every Game_* part and join the copies into one skinned mesh named Player."""
    skel = bpy.data.objects[SKELETON]
    parts = [o for o in bpy.data.collections['Game'].objects if o.type == 'MESH']
    copies = []
    for o in parts:
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        copies.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in copies:
        c.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = 'Player'
    for m in list(ob.modifiers):
        if m.type != 'ARMATURE':
            ob.modifiers.remove(m)
    ob.modifiers[0].object = skel
    ob.parent = skel
    return ob, sum(len(p.data.polygons) for p in parts)


def export():
    os.makedirs(os.path.join(OUT_DIR, 'Textures'), exist_ok=True)
    for t in TEXTURES:
        shutil.copy2(os.path.join(ROOT, 'art', 'textures', t), os.path.join(OUT_DIR, 'Textures', t))

    skel = bpy.data.objects[SKELETON]
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    old_pos = skel.data.pose_position
    skel.data.pose_position = 'REST'
    ob, n_src = joined_mesh()
    try:
        bpy.ops.object.select_all(action='DESELECT')
        skel.select_set(True)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = skel
        bpy.ops.export_scene.fbx(
            filepath=FBX, use_selection=True, object_types={'ARMATURE', 'MESH'},
            apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
            axis_forward='-Z', axis_up='Y', bake_space_transform=False,
            use_mesh_modifiers=True, mesh_smooth_type='FACE', use_tspace=False,
            add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
            use_armature_deform_only=True, armature_nodetype='NULL',
            bake_anim=False, path_mode='STRIP', embed_textures=False)
        stats = {'fbx': FBX, 'polys_src': n_src, 'polys': len(ob.data.polygons),
                 'tris': sum(len(p.vertices) - 2 for p in ob.data.polygons),
                 'materials': [s.material.name for s in ob.material_slots],
                 'groups': len(ob.vertex_groups)}
    finally:
        mesh = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(mesh)
        skel.data.pose_position = old_pos
    return stats


def check(path=FBX):
    """Re-import the FBX into a scratch scene and report what Unity will see."""
    before = set(bpy.data.objects)
    scene = bpy.data.scenes.new('FBXCheck')
    win_scene = bpy.context.window.scene
    bpy.context.window.scene = scene
    try:
        bpy.ops.import_scene.fbx(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        arm = next(o for o in new if o.type == 'ARMATURE')
        mesh = next(o for o in new if o.type == 'MESH')
        bones = {b.name for b in arm.data.bones}
        names = {g.index: g.name for g in mesh.vertex_groups}
        worst, unweighted, off_skel = 0, 0, set()
        for v in mesh.data.vertices:
            gs = [g for g in v.groups if g.weight > 0]
            worst = max(worst, len(gs))
            unweighted += not gs
            off_skel |= {names[g.group] for g in gs if names[g.group] not in bones}
        deps = bpy.context.evaluated_depsgraph_get()
        zs = [(mesh.matrix_world @ v.co).z for v in mesh.evaluated_get(deps).data.vertices]
        src = {b.name for b in bpy.data.objects[SKELETON].data.bones}
        result = {'objects': [(o.name, o.type) for o in new], 'bones': len(bones),
                  'bones_match': bones == src, 'root': [b.name for b in arm.data.bones if not b.parent],
                  'tris': sum(len(p.vertices) - 2 for p in mesh.data.polygons),
                  'materials': [s.material.name for s in mesh.material_slots],
                  'max_influences': worst, 'unweighted': unweighted,
                  'groups_not_bones': sorted(off_skel), 'height_m': round(max(zs) - min(zs), 3)}
    finally:
        for o in [o for o in bpy.data.objects if o not in before]:
            data = o.data
            bpy.data.objects.remove(o)
            if data is not None and data.users == 0:
                (bpy.data.meshes if isinstance(data, bpy.types.Mesh) else bpy.data.armatures).remove(data)
        bpy.context.window.scene = win_scene
        bpy.data.scenes.remove(scene)
    return result
