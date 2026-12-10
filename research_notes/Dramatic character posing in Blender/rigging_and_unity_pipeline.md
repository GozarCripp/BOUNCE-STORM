# Rigging anime-style humanoids in Blender and getting them into Unity 6 as a Humanoid

Researched 2026-12-09. Several official pages could not be fetched (docs.blender.org returned HTTP 403 to the fetch tool); Blender manual text was read instead from the Blender MCP server's bundled copy of the manual (`manual/addons/rigging/rigify/rig_features.rst`, `manual/addons/import_export/scene_fbx.rst`). Citations below point to the public equivalent of those pages.

## 1. Rigify workflow, IK/FK, DEF bones, and exporting only deform bones

### Takeaway
Rigify (bundled with Blender, GPL) gives a pose-friendly control rig with IK/FK switching and one-click snap/bake, but its raw DEF bones are not in a single clean hierarchy, so for Unity you need a conversion step. The best-fitting free, maintained option found is **GameRig** (GPL-2.0, built on Rigify, Blender 4.5.4 LTS and 5.0), which generates a game-ready single-hierarchy deform skeleton; the VRM add-on is a second free route.

### Cited Findings
- Rigify IK/FK: "Switching is controlled by a slider in *Rig Main Properties*, usually blending between full IK at 0 and full FK at 1." Snapping is done with a set of three buttons: the main button snaps on the current frame and auto-keys if enabled; the **Action** button bakes the snap over many keyframes per *Rig Bake Settings*; **Clear** deletes keys on those controls in the bake range. — [Blender Manual, Rigify: Generated Rig Features](https://docs.blender.org/manual/en/latest/addons/rigging/rigify/rig_features.html) (read from bundled copy)
- Rigify legs: separate IK and FK toe controls are on by default in bundled metarigs and "recommended for stable IK<->FK snapping"; an "IK->FK Snap With Roll" button keeps heel roll/rock instead of folding it into the main IK control. — [Blender Manual, Rigify rig features](https://docs.blender.org/manual/en/latest/addons/rigging/rigify/rig_features.html)
- Rigify fingers (super_finger): master control that bends the whole finger via Y scaling, FK chain, optional IK tip; intended use is "pose the finger in FK, and then enable IK after using IK->FK snap" if the tip must be pinned. A Curvature slider gives a rubber-hose effect. — [Blender Manual, Rigify rig features](https://docs.blender.org/manual/en/latest/addons/rigging/rigify/rig_features.html)
- Rigify uses Bendy Bones in its deformation (Rubber Tweak slider controls B-Bone joint smoothness). — [Blender Manual, Rigify rig features](https://docs.blender.org/manual/en/latest/addons/rigging/rigify/rig_features.html)
- GameRig (Arminando/GameRig): a Rigify-based add-on; you press **Generate GameRig** instead of Generate Rig, converting rig types to "game." equivalents. It names three Rigify problems for games: deform bones not in a single hierarchy, deform bones are scaled, bendy bones used for deformation. It "puts the deformation bones in a single hierarchy for a clean export", disables deform-bone scaling by default, and uses no bendy bones. License GPL-2.0; developed for Blender 4.5.4 LTS and 5.0; 133 commits; no Unity-specific guidance. — [GitHub: Arminando/GameRig](https://github.com/Arminando/GameRig)
- Game Rig Tools: extracts a simplified deform rig from a control rig and has an "Action Bakery" to bake animation onto it; general game-engine utility, not Unity-specific. — [Game Rig Tools docs](https://game-rig-tools-documentation.readthedocs.io/en/latest/pages/Addon_Overview.html) (license and price not confirmed)
- UnityRig (nixkuroi/UnityRig): MIT, Blender 4.0+; builds Unity-Humanoid-named rigs (Hips, Spine, Chest, LeftUpperArm, Head; fingers `{Side}{Finger}Proximal/Intermediate/Distal`) with DEF/CTRL/MCH bone collections, IK/FK, eye and jaw controls, and converts Rigify rigs; export = deform bones only, no leaf bones, Y-up / -Z forward, FBX_SCALE_ALL. Only 2 commits. — [GitHub: nixkuroi/UnityRig](https://github.com/nixkuroi/UnityRig)
- Rigify-To-Unity (vignedev): converts a Rigify rig to Humanoid-compatible, merging vertex groups of removed deform bones into kept ones. — [GitHub: vignedev/Rigify-To-Unity](https://github.com/vignedev/Rigify-To-Unity) (licence and update date not confirmed)
- Paid options (flag as paid): RigPort Rigify animation exporter, $15, Windows verification "pending"; Rig Export Preflight (Superhive) has a Unity Humanoid preset that renames deform bones to Unity names; Rigify Exporter (BlenderKit/Superhive) claims Blender 4.5/5.0 support. — [RigPort](https://superhivemarket.com/products/rigport); [Rig Export Preflight](https://superhivemarket.com/products/rig-export-preflight); [Rigify Exporter](https://www.blenderkit.com/addons/ac766b5e-b730-4763-aba8-fe8f4bea7544)
- FBX "Only Deform Bones" does not strip everything: a Blender developer replied "We need to export parent bones of deforming ones, even if those parent do not deform anything." — [Blender bug T44825](https://developer.blender.org/T44825) (old report, but the behaviour is by design)
- Unity's own Blender+Rigify page is legacy (Unity 4.6) and should not be relied on. — [Unity 4.6 manual: BlenderAndRigify](https://docs.unity3d.com/460/Documentation/Manual/BlenderAndRigify.html)

### Inferences
- Because Rigify's DEF bones are parented through MCH/ORG bones, ticking "Only Deform Bones" on a raw Rigify rig still drags non-deform parents along and gives a broken or flat hierarchy; that is why the converters exist.
- Recommended free path: GameRig if starting fresh on Blender 4.5/5.0 (posing uses Rigify-style controls, export is clean); otherwise a hand-built "game skeleton" armature with Copy Transforms constraints to the Rigify DEF bones, baked per action. UnityRig is MIT and Unity-specific but very young (2 commits), so treat it as experimental.
- Since Rigify uses B-Bones for deformation and Unity FBX import does not support B-Bones, disable B-Bone segments on deform bones (or use GameRig) before weighting.

### Gaps
- Could not confirm last-commit dates for GameRig, UnityRig, Rigify-To-Unity, or Game Rig Tools' licence and price.
- Could not read the full Rigify manual list of bone prefixes (DEF/ORG/MCH) from the bundled docs; common knowledge is DEF- = deform, ORG- = original metarig copy, MCH- = mechanism, but this was not source-verified here.

## 2. Unity Humanoid avatar requirements

### Takeaway
Unity needs at least 15 required bones in a roughly human hierarchy and a T-pose (or Enforce T-Pose fix); everything else (neck, chest/upper chest, shoulders, toes, eyes, jaw, fingers) is optional and can be mapped by hand and saved as a `.ht` Human Template.

### Cited Findings
- "A Humanoid model is a specific structure, containing at least 15 bones organized in a way that loosely conforms to an actual human skeleton." Clear names (e.g. "LeftArm", "RightForearm") improve automatic matching. — [Unity 6 manual: Importing a model with humanoid animations](https://docs.unity.com/en-us/engine/6000.0/manual/assets-and-media/asset-types/models/importing/configuringthe-avatar)
- "The T-pose is the default pose required by Unity animation and is the recommended pose to model." If bones map but pose is wrong Unity shows "Character not in T-Pose"; fix with **Pose > Enforce T-Pose** or rotate bones manually. — [same page](https://docs.unity.com/en-us/engine/6000.0/manual/assets-and-media/asset-types/models/importing/configuringthe-avatar)
- Avatar Mapping tab: required bones shown as solid circles, optional as dotted; Unity can interpolate optional bones; Body/Head/Left Hand/Right Hand sections; mapping can be saved/loaded as a text-based Human Template (`.ht`) reusable across characters; you must Apply or Revert before switching tabs. — [Unity 6 manual: Avatar Mapping tab](https://docs.unity.com/en-us/engine/6000.0/manual/animation-section/animation-mecanim/avatar-creationand-setup/class-avatar)
- Avatar Definition: "Create From This Model" (default, Unity tries to map the bones) or "Copy From Other Avatar" (needs a Source; works "As long as all the files use the same bone structure"). — [Unity 6 manual](https://docs.unity.com/en-us/engine/6000.0/manual/assets-and-media/asset-types/models/importing/configuringthe-avatar)
- Humanoid root motion uses the Body Transform (mass centre); the Root Transform is "a projection on the Y plane of the Body Transform and is computed at runtime" — i.e. Humanoid does not need a dedicated root-motion bone. — [Unity 6 manual: How Root Motion works](https://docs.unity.com/en-us/engine/6000.0/manual/animation-section/animation-mecanim/avatar-creationand-setup/root-motion)
- Blender bug tracker note: Unity "also uses Leaf Bones to determine the direction of the last bone in each finger of humanoid rigs." — via search summary of [Blender issue #105334](https://projects.blender.org/blender/blender-addons/issues/105334) (not fetched directly)

### Inferences
- Required set (from general Unity knowledge, not fetched verbatim from Unity 6 docs): Hips, Spine, Head, and per side UpperLeg, LowerLeg, Foot, UpperArm, LowerArm, Hand = 15. Optional: Chest, UpperChest, Neck, Shoulders, Toes, LeftEye/RightEye, Jaw, 3 bones x 5 fingers per hand. A typical anime game spine is Hips > Spine > Chest (> UpperChest) > Neck > Head.
- Jaw auto-mapping often grabs a wrong bone (e.g. a hair or accessory bone) — check the Head section and clear it if the character has no jaw bone.
- A-pose rest is fine as long as Enforce T-Pose is used in the avatar config; modelling in a T-pose or a mild A-pose with straight fingers avoids the "not in T-Pose" warning.

### Gaps
- Did not retrieve Unity 6's verbatim required-bone list or its exact spine/neck rules (the Unity 6 mapping page does not list them).

## 3. FBX export settings (Blender) and Unity import settings

### Takeaway
Consensus for Blender -> Unity Humanoid: export Mesh + Armature only, Apply Scaling = FBX Units Scale (or "FBX All"), Forward -Z / Up Y (or -Y/Z plus Unity's **Bake Axis Conversion**), Only Deform Bones on, Add Leaf Bones off, bake animation with each action as its own NLA strip/action. "Apply Transform" is marked experimental and community advice conflicts — test it.

### Cited Findings
- Blender FBX exporter: Scale default; "Forward / Up ... its common for applications to use Y as the up axis, in that case -Z Forward, Y Up is needed." Apply Transform "Applies object Location, Rotation, and Scale to the mesh before export, writing vertices in world space." All Actions: "Export all actions compatible with the selected armatures ... When disabled only the currently assigned action is exported." Armature section lists Primary/Secondary Bone Axis, Armature FBXNode Type, Only Deform Bones, Add Leaf Bones; Bake Animation has Key All Bones, NLA Strips, All Actions, Force Start/End Keying, Sampling Rate, Simplify. Smoothing: "Normals Only is generally the most accurate" if the importer supports custom split normals. — [Blender Manual: FBX](https://docs.blender.org/manual/en/latest/addons/import_export/scene_fbx.html) (bundled copy; several option descriptions are blank in that copy)
- Practical guide (Oct 2024): Selected Objects; Mesh + Armature only; Apply Scaling "FBX Unit Scale"; Forward -Y, Up Z; Only Deform Bones on; Add Leaf Bones off; All Actions off and push each action to an NLA strip, with a **_TPose** strip last so it becomes the default pose in Unity; in Unity enable **Model > Bake Axis Conversion** so the character faces the right way; Loop Time on for looping clips. — [bkjam: Exporting FBX from Blender to Unity](https://bkjam.github.io/posts/2024-10-19-blender-to-unity-settings)
- UnityRig's exporter uses Y-up, -Z forward, FBX_SCALE_ALL, deform-only, no leaf bones. — [GitHub: nixkuroi/UnityRig](https://github.com/nixkuroi/UnityRig)
- Apply Transform conflict: one Unity forum user called enabling "!EXPERIMENTAL! Apply Transform" critical; the same thread says it breaks Unity's Cloth weight tools; a Japanese guide says leave it off for armature models. — [Unity Discussions: Blender FBX Export Settings](https://discussions.unity.com/t/blender-fbx-export-settings/661419); [Scrapbox guide (JP)](https://scrapbox.io/aoinu607-51193926/Blender2.8%E3%81%AEUnity%E5%90%91%E3%81%91fbx_Export%E8%A8%AD%E5%AE%9A)
- Leaf bones exist so bone lengths can be recovered on re-import to Blender; most guides switch them off. — via search summary of [Blender issue #105334](https://projects.blender.org/blender/blender-addons/issues/105334)
- Unity Rig tab (Humanoid): Avatar Definition; Skin Weights default "Standard (4 Bones)" (recommended for performance), Custom exposes Max Bones/Vertex (1–32) and Max Bone Weight (smaller weights ignored, rest renormalised to 1.0); **Strip Bones** adds only bones with skin weights to the Skinned Mesh Renderer; **Optimize Game Object** stores the transform hierarchy in the Avatar/Animator for performance; **Extra Transforms to Expose** keeps chosen transforms (e.g. a hand prop socket or spring-bone chains) visible. — [Unity 6.4 manual: Rig tab](https://docs.unity3d.com/6000.4/Documentation/Manual/FBXImporter-Rig.html)
- Unity Animation tab / root motion: Root Transform Rotation "Bake into Pose" for clips with matching start/end orientation; "Based Upon" Body Orientation (default, mocap) or Original (keyframed — use for hand-keyed anime clips); Position (Y) Bake Into Pose for most clips except jumps, Based Upon Feet "prevents floating problem when blending"; Position (XZ) Bake Into Pose for idles to stop drift; green-light indicators show good bake candidates; Loop Pose distributes the start/end difference over the clip. — [Unity 6 manual: How Root Motion works](https://docs.unity.com/en-us/engine/6000.0/manual/animation-section/animation-mecanim/avatar-creationand-setup/root-motion)
- Animation masks applied at import are preferred because discarded data is omitted from the build. — [Unity 6 manual](https://docs.unity.com/en-us/engine/6000.0/manual/assets-and-media/asset-types/models/importing/configuringthe-avatar)

### Inferences
- Suggested recipe: apply rotation/scale on the armature and meshes in Blender (Ctrl+A) so they are (0,0,0)/(1,1,1); export with Apply Scaling = FBX All, Forward -Z, Up Y (or keep defaults and tick Bake Axis Conversion in Unity — pick one convention and stick with it); Only Deform Bones on; Add Leaf Bones off; Bake Animation on with NLA Strips or All Actions (each action becomes a clip named after it); Key All Bones on; Simplify 0 for small stylised clips to avoid jitter. Leave Primary/Secondary Bone Axis at Y/X defaults unless bones show twisted in Unity.
- Export animation-only FBXs (armature, no mesh) for extra clips and set their Avatar Definition to "Copy From Other Avatar" pointing at the character's avatar. Note there is an old Blender report of broken animations when exporting armatures without mesh — test early. — [Blender issue #72140](https://projects.blender.org/blender/blender-addons/issues/72140)

### Gaps
- Bundled Blender manual has blank descriptions for Apply Scalings, Apply Unit, Bone Axis, Leaf Bones etc.; no official wording obtained.
- Did not fetch Unity 6 Animation tab reference (Loop Time / Resample Curves / compression wording).

## 4. Extra non-humanoid bones (hair, skirt, accessories) and free spring bones

### Takeaway
Extra bones are kept in the FBX and the skinned mesh under a Humanoid avatar; they are simply not part of the muscle mapping, so Humanoid clips do not animate them (Generic curves on them are not retargeted) and you drive them at runtime with spring bones. Free options: UniVRM's SpringBone (MIT) and UnityChanSpringBone (Unity Technologies Japan, MIT per forks); Dynamic Bone and Magica Cloth 2 are paid.

### Cited Findings
- "Extra Transforms to Expose" lets you keep transforms that Optimize Game Object would otherwise hide — needed if a spring-bone script must find hair/skirt bones. — [Unity 6.4 manual: Rig tab](https://docs.unity3d.com/6000.4/Documentation/Manual/FBXImporter-Rig.html)
- UniVRM is MIT; VRM 1.0 code is the `com.vrmc.vrm` package (installable by git URL); SpringBone initialisation requires the T-pose (later moved to import time). A GitHub issue reports compile and import errors with UniVRM v0.131.1 on Unity 6000.5.x that the reporter fixed locally. — [GitHub: vrm-c/UniVRM](https://github.com/vrm-c/UniVRM); [vrm.dev SpringBone API](https://vrm.dev/en/api/springbone/vrm1/); [UniVRM issue #2813](https://github.com/vrm-c/UniVRM/issues/2813)
- UnityChanSpringBone: official repo `unity3d-jp/UnityChanSpringBone`, listed on OpenUPM; a Burst fork credits Unity Technologies (2018) under MIT, but another fork lists BSD-3-Clause — check the LICENSE file. uSpringBone (ECS/Job System rewrite) lists BSD-3-Clause. — [OpenUPM: com.unity.springbone](https://openupm.com/packages/com.unity.springbone/); [GitHub: EsProgram/uSpringBone via ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2FEsProgram%2FuSpringBone)
- Dynamic Bone is a commercial Asset Store asset. — search result summary, not price-confirmed ([Asset Store spring bones listing](https://assetstore.unity.com/packages/tools/animation/spring-bones-tool-242232))

### Inferences
- For a mobile toon game, author hair/skirt/sarong as short bone chains (3–4 bones each) parented to Head/Hips/Chest, weight them in Blender, export as deform bones, and add UniVRM VRM10 SpringBone or UnityChanSpringBone components in Unity. Keep them out of the humanoid mapping.
- Hand-keyed secondary motion on those bones can be added in Blender, but in Humanoid clips non-mapped bone curves are not retargeted; use a separate Generic clip/layer or let spring bones handle it.

### Gaps
- Did not verify UnityChanSpringBone's own LICENSE file, last update, or Unity 6 compatibility; Magica Cloth 2 price not checked; Unity's Animation Rigging package (Damped Transform as a spring substitute) not researched.

## 5. VRM Add-on for Blender: useful or not?

### Takeaway
Yes, as a free helper: it auto-assigns humanoid bones for Rigify, VRoid and Mixamo rigs, edits and previews spring bones, and sets MToon toon materials, which suits anime women. It ties you to the VRM format/UniVRM though; plain FBX stays simpler for a custom-shaded mobile game.

### Cited Findings
- Supports Blender 2.93 to 5.3 (separate download for 4.2+); VRM and VRM Animation (VRMA) import/export; automatic VRM Humanoid bone assignment "with support for Rigify, VRoid, and Mixamo rigs"; spring bone editing and preview; MToon and PBR materials; Python API; development taken over from @iCyP after v0.79. — [VRM Add-on for Blender site](https://vrm-addon-for-blender.info/en-us/)
- Repository shows MIT and GPL-3.0 licence files. — [GitHub: saturday06/VRM-Addon-for-Blender](https://github.com/saturday06/VRM-Addon-for-Blender)

### Inferences
- Pros: spring bones and colliders authored in Blender travel with the file; humanoid mapping is explicit; MToon gives an anime look in Unity via UniVRM. Cons: adds UniVRM (and its Unity 6 compat risk) as a dependency; MToon may clash with a custom URP toon shader; VRM is aimed at avatars, not multi-clip game animation (clips still need FBX or VRMA).
- A hybrid works: use the add-on only to check humanoid bone assignment and spring-bone layout, then export FBX.

### Gaps
- Latest release number/date not obtained.

## 6. Bone count and skinning budget for mobile

### Takeaway
Unity's (older) manual says keep bones under about 30 on mobile and at most 4 weights per vertex; current docs keep "Standard (4 Bones)" as the recommended default. A full humanoid with fingers plus hair/skirt chains goes well past 30, so budget around 50–70 and profile.

### Cited Findings
- "keep the number below thirty for mobile devices"; 15 extra bones on a 30-bone rig costs about 50% more operations in Generic mode; linear blend skinning with max four influences per vertex recommended. — [Unity 2019.4 manual: Modeling characters for optimal performance](https://docs.unity3d.com/2020.1/Documentation/Manual/ModelingOptimizedCharacters.html) (older-version page, flagged)
- Skin Weights "Standard (4 Bones)" recommended for performance; Max Bones/Vertex 1–32; Strip Bones removes unweighted bones from the renderer. — [Unity 6.4 manual: Rig tab](https://docs.unity3d.com/6000.4/Documentation/Manual/FBXImporter-Rig.html)
- Forum view: per-vertex weight count matters most, but fewer bones still perform better. — [Unity forum: why bone count matters](https://forum.unity.com/threads/why-bone-count-matters.501339/)

### Inferences
- Rough budget: 15 required + ~7 optional body (chest, upper chest, neck, shoulders x2, toes x2) + eyes/jaw 3 + fingers 30 = ~55; hair/skirt chains add 10–25. For mobile, consider 2-bone fingers or a mitten/thumb-only hand for distant gameplay models and keep full fingers for close-up/portrait models; use 2–4 weights per vertex (2 is common for stylised mobile characters), enable Optimize Game Object, and expose only spring-bone transforms.
- The "~60 bones" target in the brief is consistent with this estimate but is not an official Unity number.

### Gaps
- No current (Unity 6) official mobile bone-count figure found; the 30-bone guidance is from 2017–2020-era manuals.
