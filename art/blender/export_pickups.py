# Exports the three pickups from pickups.blend to Unity as FBX (no Unity needed).
# Run inside Blender after build_pickups.py: exec(open(r"...\export_pickups.py").read())
# Strips the preview-only outline (modifier + material slot); the Unity Toon.shader draws outlines.
# Settings from art/ART_BIBLE.md: Apply Transform, Forward -Z, Up Y, 1 unit = 1 m, origin at centre.
import bpy, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), '..', '..'))
OUT_DIR = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Pickups')
NAMES = ('Pickup_Power', 'Pickup_Gem', 'Pickup_Bomb')


def export_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    done = {}
    for name in NAMES:
        src = bpy.data.objects[name]
        me = src.data.copy()
        while me.materials and me.materials[-1] and me.materials[-1].name == 'PREVIEW_Outline':
            me.materials.pop()
        src.name = name + '_src'          # free the name so the exported object is called exactly <name>
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (0, 0, 0)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = os.path.join(OUT_DIR, name + '.fbx')
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={'MESH'},
            apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
            axis_forward='-Z', axis_up='Y', bake_space_transform=True,
            use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=False,
            add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        src.name = name
        done[name] = {"path": path, "tris": sum(len(p.vertices) - 2 for p in src.data.polygons),
                      "materials": [m.name for m in src.data.materials if m and m.name != 'PREVIEW_Outline']}
    return done
