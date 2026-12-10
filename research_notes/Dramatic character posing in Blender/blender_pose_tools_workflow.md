# Blender posing tools and a reusable pose/animation library workflow (free tools only)

> Source note: docs.blender.org and developer.blender.org returned HTTP 403 to automated fetches. Blender manual and Python API facts below were read from the offline copy of the official Blender manual and API reference bundled with the Blender MCP add-on (`blmcp/data/manual`, `blmcp/data/api`). Its `bpy.types.Action` page has no `fcurves` property and says "Since Blender 4.4 actions are automatically updated to layered actions", so the bundle matches Blender 5.x. Links point to the matching public manual and API pages.

## Pose Mode essentials: selection, rotation modes, mirroring, in-between tools, Auto IK, constraints, reset

### Takeaway
Everything a game pose set needs is built in: Copy Pose / Paste Pose Flipped (Ctrl-C / Shift-Ctrl-V), X-Axis Mirror for `.L`/`.R` bones, Push/Relax/Breakdowner, Auto IK, and Clear Transform (Alt-G/R/S). Pose bones default to quaternion rotation, and scripts must respect each bone's `rotation_mode`.

### Cited Findings
- **Copy/Paste Pose:** Pose → Copy Pose / Paste Pose / Paste Pose Flipped; shortcuts Ctrl-C, Ctrl-V, Shift-Ctrl-V. Paste Pose Flipped pastes the "X axis mirrored" buffered pose. — [Manual: Copy/Paste Pose](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/copy_paste.html)
- The copy buffer works across armatures, scenes and files within one Blender session, but it is not saved. There is only one buffer. Only selected bones are copied, while pasting ignores selection and matches bones by name. Values are stored in each bone's own space, so the result depends on the target's rest pose and parent pose. — [Manual: Copy/Paste Pose](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/copy_paste.html)
- **X-Axis Mirror** (Sidebar → Tool → Options, Edit and Pose Mode): when bones come in pairs with side suffixes (".R"/".L", "_right"/"_left"), transforming one mirrors its counterpart across the armature's local X axis. **Relative Mirror** accounts for relative transforms, but it is not supported with Auto IK enabled. — [Manual: Pose Tool Settings](https://docs.blender.org/manual/en/latest/animation/armatures/posing/tool_settings.html)
- **Auto IK** (Sidebar → Tool → Pose Options): moving a bone turns on IK up its *connected* parent chain. PageUp/PageDown or the mouse wheel changes the chain length. The initial length 0 means unlimited, so you must increase it more than once to get a finite chain longer than 1. The manual calls it "more limited" than an IK constraint but useful for quick posing. — [Manual: Pose Tool Settings](https://docs.blender.org/manual/en/latest/animation/armatures/posing/tool_settings.html)
- **In-between tools** (Pose → In-Betweens):
  - Push Pose from Breakdown (Ctrl-E) and Relax Pose to Breakdown (Alt-E) need surrounding keys.
  - Push Pose from Rest Pose and Relax Pose to Rest Pose need only one keyframe. They exaggerate a pose away from rest, or soften it back toward rest.
  - The Pose Breakdowner (toolbar, LMB-drag) can be limited with G/R/S, B (bendy bones), C (custom properties) and X/Y/Z.
  - Blend to Neighbor is Shift-Alt-E.
  — [Manual: In-Betweens](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/in_betweens.html)
- **Reset to rest:** Pose → Clear Transform → All, or Alt-G / Alt-R / Alt-S for location, rotation and scale. *Reset Unkeyed* returns bones to their keyframed state. — [Manual: Clear Transform](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/clear.html)
- **Rotation mode:** `PoseBone.rotation_mode` defaults to `'QUATERNION'`, and "values from other rotation modes are not used". — [API: PoseBone](https://docs.blender.org/api/current/bpy.types.PoseBone.html)
- The manual also has a *Flip Quats* page (`posing/editing/flip_quats.rst`) for fixing quaternion sign flips between keys, and pages on Inverse Kinematics and Propagate. — [Manual: Posing → Editing](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/index.html)

### Inferences
- **Rotation modes:**
  - Quaternion (the default) avoids gimbal lock and interpolates cleanly. Unity imports bone rotations as quaternions anyway, so leave body bones on quaternion.
  - Switch a bone to Euler (for example XYZ) only where a single-axis curve is easier to edit, such as a hinge elbow or knee, or a tail wag.
  - Pick one mode per bone and never mix modes within a clip. Inactive-mode values are ignored, so a script that writes `rotation_euler` to a quaternion bone silently does nothing.
- **Mirror workflow for an asymmetric "firing" pose:** pose the right arm, select both arms, Ctrl-C, then Shift-Ctrl-V. This gives the left-handed variant for free, provided bones follow the `.L`/`.R` naming.
- **Constraints:**
  - An IK constraint on hands and feet (with a pole target) is better than Auto IK for repeatable poses.
  - Damped Track suits eyes, or a head that "looks at" a target during a boss taunt.
  - Copy Rotation can drive hair or cape chains.
  - Constraint results only reach FBX if the animation is baked on export ("Bake Animation"), so keep that option on.
  - These constraint uses are general rigging practice. This research did not fetch a primary source for each one.

### Gaps
- The Push/Relax and Breakdowner pages give no numeric guidance on exaggeration. Exaggeration is an artistic judgement.

## Pose Library in current Blender (Asset Browser pose assets)

### Takeaway
A pose asset is a single-frame Action marked as an asset. You create one with *Create Pose Asset* (Pose menu or Action Editor), apply it from the 3D Viewport Asset Shelf (click to apply, drag to blend) or from the Asset Browser (Apply, Apply Flipped, Blend, Select Bones), and store it in an asset-library `.blend` that every character file can use.

### Cited Findings
- "A *pose asset* is an action that has been marked as asset, and that contains exactly **one frame of animation** data." Each pose is its own Action data-block, with its own name, preview and catalog. — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Add-on status:** the Pose Library UI "is implemented as an add-on. This add-on is enabled by default". The building blocks live in core Blender, while the add-on holds only the UI and the rules for what gets stored. (This is from the 5.x-era bundled manual.) — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Creating a pose:** pose the character, **select the relevant bones**, then click *Create Pose Asset* in the Action Editor or 3D Viewport → Pose menu (operator `poselib.create_pose_asset`).
  - It keys location, rotation, scale and Bendy Bone properties of the selected bones.
  - With the "Current File" library chosen, the action lives in the current file. With another library chosen, Blender writes a separate `.asset.blend` holding just that asset, which "cannot be opened as a normal blend file to modify it".
  — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Slots:** a pose asset can hold poses for several armatures as separate slots. When applying, Blender picks the best-matching slot and falls back to the first. The manual recommends **single-slot actions for generic poses**. — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Copying a pose into a library file:**
  1. Click *Copy Pose as Asset* in the Action Editor.
  2. On an existing pose asset, choose *Open Blend File*. A second Blender opens the library file.
  3. In that Blender, click *Paste as New Asset*, then save and quit.
  4. The original Blender refreshes its Asset Browser automatically.
  — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Previews** are rendered with the active **scene camera** using the **Workbench** engine. Use *Generate Preview* to re-render. — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Modifying a pose** (right-click a pose asset, `poselib.modify_pose_asset`) has four modes: Adjust Pose, Replace, Add, Remove. It works only for assets in the current file or in exported `.asset.blend` files. — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Applying from the Asset Browser** (armature active and in Pose Mode):
  - *Apply Pose* affects only the selected bones if any are selected, so poses can be layered (for example a fist pose, then an open index finger). Double-click also applies.
  - *Apply Pose Flipped* mirrors left/right.
  - *Blend Pose*: drag right to blend, left to subtract, Tab to toggle against the original, E to extrapolate beyond 100%, Ctrl while blending to blend flipped.
  - *Select/Deselect Pose Bones* selects the bones a pose uses.
  — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- **Applying from the 3D Viewport:** poses sit in the **Asset Shelf**. The old Sidebar Pose Library panel now only holds a button that opens the shelf. A single click applies a pose, the arrow keys browse poses, and dragging a thumbnail left/right blends it in. — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)

### Inferences
- **Recommended storage for this project:**
  - Keep one `art/poses/bouncestorm_poses.blend`, registered as an Asset Library (Preferences → File Paths → Asset Libraries).
  - Link or append each character's rig into it, plus a dedicated preview camera and Workbench settings, for example single-colour flat lighting so thumbnails show silhouettes.
  - Organise catalogs per character and per category (Idle / Fly / Fire / Victory / Defeat / Boss).
- Pose assets are reference and blocking material inside Blender. They are not what ships. What ships is the keyed clip Actions (next section).
- Name bones identically across hero and boss rigs (for example a shared Rigify-style or MPFB naming scheme). Generic single-slot poses then transfer between characters by bone name.

### Gaps
- No primary release note was fetched on whether the Pose Library add-on moved to the Extensions platform or into core in 4.2–5.x. The bundled manual still describes it as a default-enabled add-on.

## Actions, NLA and slotted/layered actions (4.4+): storing poses and loops so they export to FBX as clips

### Takeaway
Since 4.4 every Action is a layered, slotted action (one layer, one strip, F-Curves grouped in a per-slot channelbag). In 5.0 the legacy `Action.fcurves` API was removed. For Unity, author one Action per clip (Idle, Fly, Fire…), keep each single-slot, give it a fake user, and export FBX with *Bake Animation* plus *All Actions* (or *NLA Strips*).

### Cited Findings
- An animated data-block points at an **Action plus a Slot**. Slots let one action hold distinct data for several data-blocks, and any data-block can use any slot. Internally, actions have layers and strips that are "not currently exposed in the UI" but "*are* exposed in the Python API". — [Manual: Actions → Action Slots](https://docs.blender.org/manual/en/latest/animation/actions.html)
- `Action.is_action_legacy`: "Since Blender 4.4 actions are automatically updated to layered actions." The 5.x API exposes `Action.layers`, `Action.slots`, `frame_range`, `use_frame_range` and `use_cyclic`, and no `Action.fcurves`. — [API: Action](https://docs.blender.org/api/current/bpy.types.Action.html)
- The 5.0 API change log lists `fcurves`, `groups` and `id_root` as **removed** from `bpy.types.Action`. F-Curves now live on `ActionChannelbag.fcurves`. — [API 5.0 change log](https://docs.blender.org/api/5.0/change_log.html); [API: ActionChannelbag](https://docs.blender.org/api/5.0/bpy.types.ActionChannelbag.html)
- The replacement pattern is `anim_utils.action_get_channelbag_for_slot(anim_data.action, anim_data.action_slot)`, then iterating `channelbag.fcurves`. — [Blender Artists: How to access fcurves in Blender 5.0](https://blenderartists.org/t/how-to-access-fcurves-in-blender-5-0/1623022/8)
- `AnimData` has `action_slot`, `action_suitable_slots` and `last_slot_identifier`. — [API: AnimData](https://docs.blender.org/api/current/bpy.types.AnimData.html)
- **FBX exporter, All Actions:** "Export all actions compatible with the selected armatures start/end times which are derived from the keyframe range of each action. When disabled only the currently assigned action is exported." The other relevant options (Bake Animation, Key All Bones, NLA Strips, Force Start/End Keying, Sampling Rate, Simplify, Only Deform Bones, Add Leaf Bones) are listed but undocumented ("todo") in the manual. Importing with "Ignore Leaf Bones" skips end bones. — [Manual: FBX add-on](https://docs.blender.org/manual/en/latest/addons/import_export/scene_fbx.html)
- `bpy_extras.anim_utils.bake_action(obj, *, action, frames, bake_options)` and `bake_action_objects(...)` exist for baking constraints or IK into plain keys before export. — [API: bpy_extras.anim_utils](https://docs.blender.org/api/current/bpy_extras.anim_utils.html)

### Inferences
- **A "pose" that ships** (for example a boss-intro hold frame) should be a short Action:
  - Key it on frame 1 and on the last frame, with *Manual Frame Range* (`use_frame_range`) set.
  - Even static holds export best as 2+ frames, because some importers drop 1-frame clips (not verified).
  - Loops (idle, hover) should start and end on identical keys, with `use_cyclic` on. Tick Loop Time in Unity's clip import settings.
- **Naming:** use `CharName_Idle`, `CharName_Fire`, and so on.
  - Give every action a Fake User (`action.use_fake_user = True`) so unassigned clips survive save and reload and are still exported with *All Actions*.
  - Unity usually shows FBX takes as `Armature|ActionName` (common knowledge, not verified here).
- **NLA:** push each finished action down to an NLA track. *NLA Strips* export then gives one take per strip, which is an alternative to *All Actions*. Never export with both, because that duplicates clips.
- Recommended FBX animation settings for a Unity humanoid/generic rig (practitioner consensus, not documented in the manual):
  - Only Deform Bones on, Add Leaf Bones off.
  - Bake Animation on, Key All Bones on.
  - Force Start/End Keying on, Simplify at 0 to 0.5.
  - Apply Transform off, with Forward and Up axes set for Unity.

### Gaps
- No primary source was found on how the 4.4+ FBX exporter handles multi-slot actions. The safe assumption is one slot per action and one armature per FBX.
- The full 4.4 and 5.0 animation release notes could not be fetched (HTTP 403).

## Scripting poses via Python (agent-driven Blender)

### Takeaway
Drive poses through `obj.pose.bones[name]` local channels (`location`, `rotation_quaternion` / `rotation_euler` matching `rotation_mode`, `scale`) or through `matrix_basis`. Key them with `keyframe_insert`, and call `view_layer.update()` before reading `pb.matrix` (armature space, after constraints). In 5.x, read F-Curves through channelbags, never `action.fcurves`.

### Cited Findings
- `PoseBone.matrix_basis` is "alternative access to location/scale/rotation relative to the parent and own rest bone" (local space). `PoseBone.matrix` is the "final 4×4 matrix after constraints and drivers are applied, in the armature object space". — [API: PoseBone](https://docs.blender.org/api/current/bpy.types.PoseBone.html)
- `rotation_mode` defaults to `'QUATERNION'`, and values of other rotation modes are not used. — [API: PoseBone](https://docs.blender.org/api/current/bpy.types.PoseBone.html)
- In 5.x, use `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot)` to reach F-Curves. — [Blender Artists thread](https://blenderartists.org/t/how-to-access-fcurves-in-blender-5-0/1623022/8); [API 5.0 change log](https://docs.blender.org/api/5.0/change_log.html)
- The Blender MCP server instructions tell agents to update the dependency graph after changes before reading computed properties such as world matrices. — Blender MCP server instructions (local tool documentation)

### Inferences
Suggested pattern, assembled from the API facts above and not run during this research:

```python
import bpy
from mathutils import Quaternion, Euler

POSE = {  # local-space values relative to rest; store per bone
    "upper_arm.R": {"rot": (0.92, 0.0, 0.0, -0.38)},          # quaternion w,x,y,z
    "forearm.R":   {"rot": (0.97, 0.24, 0.0, 0.0)},
    "spine.003":   {"rot_euler": (0.2, 0.0, 0.1), "mode": "XYZ"},
}

def apply_pose(arm, pose, frame=None):
    for name, ch in pose.items():
        pb = arm.pose.bones.get(name)
        if pb is None:
            continue                      # rig mismatch: skip, don't crash
        if "mode" in ch:
            pb.rotation_mode = ch["mode"]
        if "loc" in ch:
            pb.location = ch["loc"]
        if "rot" in ch:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Quaternion(ch["rot"]).normalized()
        if "rot_euler" in ch:
            pb.rotation_euler = Euler(ch["rot_euler"], pb.rotation_mode)
        if frame is not None:
            pb.keyframe_insert("location", frame=frame, group=name)
            dp = "rotation_quaternion" if pb.rotation_mode == 'QUATERNION' else "rotation_euler"
            pb.keyframe_insert(dp, frame=frame, group=name)
    bpy.context.view_layer.update()      # before reading pb.matrix / world positions

def capture_pose(arm, bone_names=None):
    out = {}
    for pb in arm.pose.bones:
        if bone_names and pb.name not in bone_names:
            continue
        loc, rot, scl = pb.matrix_basis.decompose()   # local space, rotation_mode-independent
        out[pb.name] = {"loc": tuple(loc), "rot": tuple(rot), "scale": tuple(scl)}
    return out
```

- **Clip creation:** create the action and assign it (`arm.animation_data_create(); act = bpy.data.actions.new("Hero_Idle"); arm.animation_data.action = act`). From 4.4, a slot is created or assigned automatically on the first keyframe_insert. Check `arm.animation_data.action_slot` afterwards.
- **Pitfalls:**
  1. Writing to the wrong rotation property for the bone's mode.
  2. Treating values as world-space. `location` and rotation are relative to the rest bone and parent. Use `arm.convert_space(pose_bone=pb, matrix=M, from_space='POSE', to_space='LOCAL')` (a method on Object) to convert armature-space targets.
  3. Reading `pb.matrix` before `view_layer.update()`.
  4. Quaternion sign flips between keys. Make consecutive keys use the same hemisphere (`q.make_compatible(prev)`), or use the Flip Quats operator.
  5. Using the removed `action.fcurves` in 5.x.
  6. Forgetting `use_fake_user` on clip actions.
- **Mirroring in script:**
  - The simplest route is `bpy.ops.pose.copy()` then `bpy.ops.pose.paste(flipped=True)` in Pose Mode with the right context.
  - Data-only mirroring of a symmetric rig: swap `.L`/`.R` names, keep `w` and `x`, negate `y` and `z` of the quaternion, and negate the location's x. This holds only for rigs whose bone rolls are mirrored symmetrically. Verify visually.

### Gaps
- The exact signature and None-return behaviour of `action_get_channelbag_for_slot` could not be verified in the bundled API (its anim_utils page lists only bake functions).

## Grease Pencil v3 (4.3+) for gesture lines and thumbnails before posing

### Takeaway
Blender 4.3 rebuilt Grease Pencil objects (v3). Annotations still use the legacy GP ID. For gesture lines over a camera view, either use the Annotate tool with view-locked placement (quick, not scene data), or add a Grease Pencil object parented to the camera and draw on its view plane (persistent, can be keyed for thumbnails).

### Cited Findings
- In 4.3, "annotations still use the legacy Grease Pencil ID type to store their data". The Screen Space stroke-thickness option was removed from GP object-data properties. — [Grease Pencil migration to 4.3](https://developer.blender.org/docs/release_notes/4.3/grease_pencil_migration/)
- **Annotate tool placement:** "3D Cursor" makes annotations part of the 3D scene (or draws them on the surface under the mouse). A view-locked/2D option keeps them stuck to the screen. — [Manual 4.3 (de): Annotate Tool](https://docs.blender.org/manual/de/4.3/interface/annotate_tool.html)
- The Grease Pencil draw mode has *Drawing Planes* and *Stroke Placement* settings (manual pages `grease_pencil/modes/draw/drawing_planes.rst` and `stroke_placement.rst`). — [Manual: Grease Pencil Draw Mode](https://docs.blender.org/manual/en/latest/grease_pencil/modes/draw/index.html)

### Inferences
- **Workflow:**
  1. Set the game camera (Numpad 0).
  2. Add → Grease Pencil → Blank, parented to the camera, with Drawing Plane = View.
  3. Draw a single line-of-action curve per pose, plus a stick-figure thumbnail, on a frame per pose.
  4. Pose the rig to match.
  5. Hide the GP object before exporting (exclude it from export selection).
- An AI agent can create GP v3 strokes through Python, but the v3 API differs from the 4.2 API (`GreasePencilv3` data and drawings). Check the bundled API before scripting.

### Gaps
- No source was found that describes this camera-thumbnail workflow end to end. It is synthesised from the tool docs.

## Free pose reference sources and licences (reference-only vs. usable in a commercial game)

### Takeaway
For data that goes into the shipped game, only CMU mocap (no resale of the raw data), Blender Studio rigs (CC-BY with credit) and MakeHuman/MPFB core assets (CC0) are clean free options. Bandai Namco's dataset is non-commercial and so reference-only. Mixamo and VRoid are free but proprietary, so they fail the project's FOSS rule. Photo and drawing sites are reference-only.

### Cited Findings
- **CMU Graphics Lab Motion Capture Database:**
  - The page is headed "free for all uses". Commercial products may include the data, but the data "may not [be] resell[ed] directly", even converted. Acknowledgement is requested in publications.
  - Derivative repackagings carry their own licences, for example a 4TU FBX conversion under CC BY-NC 4.0 and a Hugging Face copy tagged CC-BY-4.0.
  — [CMU mocap resources](https://mocap.cs.cmu.edu/resources.php); [4TU FBX conversion](https://data.4tu.nl/datasets/0448aab2-3332-449f-a8e2-d208cb58c7df)
- **Bandai Namco Research Motiondataset:** the current README lists CC BY-NC 4.0. A 2022 news report said CC BY-NC-ND 4.0 and AI-R&D-only. Both versions are non-commercial. — [GitHub README](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md); [Automaton](https://automaton-media.com/en/news/20220430-12213/)
- **Mixamo:**
  - Adobe's help page says the characters and animations are royalty-free for personal, commercial and non-profit projects, including video games, and free with an Adobe ID.
  - An Adobe community FAQ (an employee post, not the official FAQ) says you may not redistribute the raw files as asset products.
  — [Mixamo FAQ (Adobe)](https://helpx.adobe.com/be_en/creative-cloud/faq/mixamo-faq.html); [Adobe community FAQ](https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775)
- **Blender Studio:** content is "generally released under CC-BY", copyright Blender Foundation, reusable "also commercially" with attribution. Each asset page states its licence. Example credit: "Huginn Rig (CC-BY) Blender Foundation | studio.blender.org". — [Blender Studio licensing](https://studio.blender.org/projects/singularity/pages/licensing/); [Huginn character](https://studio.blender.org/characters/huginn/)
- **MakeHuman / MPFB:**
  - All core assets are CC0 and the MPFB code is GPL.
  - Exported models can be sold.
  - The CC0 blanket covers only MakeHuman-provided content. Community assets may be CC-BY.
  - MPFB 2 code is GPLv3 and its bundled assets CC0.
  — [MakeHuman licence](https://static.makehumancommunity.org/about/license.html); [Can I sell models](https://static.makehumancommunity.org/oldsite/faq/can_i_sell_models_created_with_makehuman.html); [CG Channel on MPFB 2](https://www.cgchannel.com/2025/03/check-out-open-source-blender-character-generation-plugin-mpfb-2)
- **VRoid Studio:** the guidelines allow commercial sale and use of meshes, textures and preset items unless special clauses apply. Exported model data can be sold. pixiv keeps the copyright to the data it provides. Third-party VRoid assets often add their own restrictions. — [VRoid Studio Guidelines](https://vroid.com/en/studio/guidelines)
- **AdorkaStock:**
  - Licensed CC BY 3.0, which allows commercial use with credit.
  - An older FAQ waives attribution for pure reference use.
  - Line of Action hosts AdorkaStock sets with permission and forbids scraping or AI training on its photosets.
  — [AdorkaStock licence](https://www.deviantart.com/adorkastock/journal/AdorkaStock-License-Agreement-240581233); [Line of Action article](https://line-of-action.com/en/article/adorkastock-references-in-the-line-of-action-line-up); [Line of Action about](https://line-of-action.com/en/about)

### Inferences
| Source | Use as visual reference | Ship its data in a commercial game | Fits the project's FOSS-only rule? |
|---|---|---|---|
| CMU mocap | Yes | Yes (embedded, not resold); credit is good practice | Yes (free data, permissive terms, not a formal open licence) |
| Bandai Namco Motiondataset | Yes (study) | **No** (NC) | No |
| Mixamo | Yes | Allowed by Adobe, but proprietary and needs an Adobe ID | **No**: free but not open |
| Blender Studio rigs/characters | Yes | Yes, with CC-BY credit | Yes |
| MakeHuman / MPFB core assets | Yes | Yes (CC0) | Yes |
| VRoid Studio | Yes | Allowed by pixiv terms | **No**: proprietary freeware |
| AdorkaStock photos | Yes | Photos themselves CC BY 3.0, but you would not ship photos | Reference-only in practice |
| Line of Action, SketchDaily, Posemaniacs | Yes (drawing practice) | No (no data licence found) | Reference-only |

- **Agent-specific caution:** Line of Action bans scraping, so an AI agent should not bulk-download its images. A human can browse it for reference.
- For an anime-style cast, the strongest FOSS route is an **MPFB 2 CC0 base**, restyled and re-proportioned, rigged with Blender's built-in Rigify (GPL tool, output unrestricted) or MPFB's own rig. Blender Studio CC-BY rigs are good for study and pose-testing but stylistically fixed.

### Gaps
- The terms for Posemaniacs and SketchDaily were not checked. Treat them as reference-only.
- Whether Bandai Namco's licence is NC or NC-ND (sources disagree) was not settled. Neither allows commercial use.
- The full VRoid Terms of Use (Articles 5 and 11) were not read.

## Checking poses, and a recommended game pose-set workflow

### Takeaway
Check every pose through the actual game camera, in flat single-colour silhouette, and mirrored. Build the set as Pose Library assets for blocking, then as keyed single-slot Actions exported via FBX.

### Cited Findings
- Workbench shading has a "Single" colour option that renders "the whole scene using a single color. The color can be chosen". Pose-library previews render with Workbench through the scene camera, so a silhouette camera setup doubles as a thumbnail setup. — [Manual: Viewport Shading](https://docs.blender.org/manual/en/latest/editors/3dview/display/shading.html); [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html)
- Apply Pose Flipped and Paste Pose Flipped give instant mirror checks and left/right variants. — [Manual: Pose Library](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/pose_library.html); [Manual: Copy/Paste](https://docs.blender.org/manual/en/latest/animation/armatures/posing/editing/copy_paste.html)

### Inferences
- **Silhouette check:** Viewport Shading → Lighting Flat, Color Single (black) on a white world. Turn off overlays (Shift-Alt-Z) and view through the game camera (Numpad 0). A good action pose reads in silhouette: limbs off the body, a clear line of action, no tangents.
- **Mirror check:** apply the pose flipped, or temporarily set the camera's Scale X to −1 (or flip the render in an image viewer). Errors in balance and drawing show up immediately.
- **Camera matching:** add a camera with the game's FOV and angle (top-down or side-scroller as in `index.html`) and lock it (*Lock Camera to View* off). Judge every pose only from that view.
- **Recommended pose set**, one Action each plus a pose asset for the key frame:
  1. **Idle:** 1–2 s loop, 3 keys (A, breathe, A), subtle bob. Use Push from Rest on the key pose for anime exaggeration.
  2. **Fly/Hover:** loop, body tilted into the direction of travel, legs trailing, hair and cape secondary keys offset by 1–2 frames.
  3. **Fire:** short one-shot (anticipation, recoil, settle), 6–12 frames. Mirror with Paste Flipped for the off-hand variant.
  4. **Victory:** one-shot plus a held end pose (the end pose is also a library asset for screens and thumbnails).
  5. **Defeat:** one-shot fall or slump plus a hold.
  6. **Boss taunt:** one-shot, with a Damped Track head to the player and big silhouette (arms out).
  7. **Boss intro:** hold pose (2+ keyed frames) plus a reveal one-shot.
- **Build order:**
  1. Sketch the gesture in Grease Pencil on the camera.
  2. Block with Auto IK or IK constraints.
  3. Save a pose asset.
  4. Key the Actions.
  5. Check silhouette and mirror.
  6. Bake constraints (`anim_utils.bake_action` or the FBX bake).
  7. Export FBX with All Actions.
  8. Import into Unity and set Loop Time on loops.

### Gaps
- No primary source was found for game-specific FBX→Unity clip settings in Blender 5.x. These should be validated with a one-clip test export.
