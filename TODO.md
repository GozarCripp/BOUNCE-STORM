# BOUNCE STORM — Project Checklist

This file is the project's memory. Read it at the start of every session.
Rule: one item at a time. Finish it, tick it, commit, then start the next one.

## Decisions so far
- Goal: release on Google Play and the Apple App Store.
- Engine: Unity 6.6 + URP. Art: Blender, toon-shaded, imported as .fbx. Full design notes: `GAME_DESIGN.md`.
- `index.html` = the original browser version. It's the reference for gameplay; leave it as is.
- Local project folder (David's PC): `C:\Users\david\OneDrive\Desktop\BOUNCESTORM`
- Commits are made under the alias **brandy**.

## Phase 0 — Setup
- [x] Put the browser version in the repo (`index.html`)
- [x] Planning interview → `GAME_DESIGN.md`, `CLAUDE.md`
- [x] Clone this repo into `C:\Users\david\OneDrive\Desktop\BOUNCESTORM` and install Claude Code on the PC
- [x] Add the Android build module to Unity 6.6 (Unity Hub → Installs → Add modules)
- [x] Create the Unity 6.6 URP 3D project in `unity/` (`new-unity-project` skill, guided mode) with git and a Unity .gitignore
- [x] Set the visual baseline: toon shader and outlines, portrait 9:16 camera, URP mobile quality

## Phase 1 — Port core gameplay (placeholder shapes)
- [x] Drag-anywhere movement + auto-fire (keyboard in editor)
- [x] Player shots: spread shot and focus shot
- [x] Enemy bullets, hit detection, bullet pooling
- [x] Enemy waves: saucer, flamingo, beach-ball turret
- [x] Boss fight: arrival after the waves, 3 phases and their patterns, defeat, stage clear (placeholder model)
- [x] Boss health bar, name and taunt bubbles (HUD)
- [x] Score, chain multiplier, graze bonus, bomb gauge
- [x] Bomb, lives, game over, local high score save
- [x] Easy and Arcade modes (Easy = bigger hitbox, continues)
- Balance pass: staying in the middle and wiggling beats the waves too easily (David's play-test). Measured with the `BalanceProbe` play-mode test (explicit; run by name): a bot that camps the bottom centre and dodges simply goes untouched through stage 1's waves in 6/6 runs. Split into:
  - [x] Balance 1: aimed shots lead her movement; fire and waves get denser through a stage (Easy gentler)
    - Done 2026-12-10: half the aimed volleys lead her (all of them leading made a wiggle *safer*: shots went where she'd turned away from); `Difficulty.Heat` ramps fire (+60%, Easy +30%) and wave rate (+40%, Easy +20%) up to the boss. Probe after: the camper is still untouched 6/6, and only 0.06 bullets a second even pass near her. Aim isn't the problem: almost no fire reaches the bottom centre, so Balance 2 is the real fix.
  - [x] Balance 2: new wave shapes: lines that cross from the sides, enemies that sweep down the centre
    - Done 2026-12-21: **crossers** (a saucer line flying straight across low down, beside her) and **swoopers** (a chain diving in a U down to her row; Easy stays above her). Side saucers keep firing low down but never within 90 px of her. New mix: line 20%, column 10%, flamingo 15%, turret 10%, crossers 25%, swoopers 20%; `WaveSpawner.SideWaves` off gives the browser mix back. Probe, camper over 10 runs, browser waves → new: hit 0/10 → 2/10, grazes 0.05 → 0.13 per second, pushed from the middle 2.3 → 5.1 units. Deliberately not tuned until the instant-reflex bot dies (that would be too hard for people): David judges on the phone.
  - [x] ~~Balance 3 (only if the probe and David still find it easy): waves from behind, with a warning first~~ Not needed: David's play-test after Balance 2 (2026-12-21): "plays very well". Revisit only if the phone check says otherwise.
  - [x] Balance check on the phone
    - Done 2026-12-24 on David's moto g stylus (2026): "Balance is good. It gets really difficult... the game is really balanced. I like where it's at." Bosses feel like a slog, more so after a couple of hits, but he accepts that for Arcade ("put another quarter in"): no change now; revisit boss length only if it comes up again.

## Phase 2 — Port the look
- [x] Water shader matching the browser version (top priority, keep it as is)
- [x] Sky + day/sunset/night stage looks
- [x] Islands, palms and floating props (placeholders)
- [x] Bloom/tonemapping post-processing (URP Volume)
- [x] Slow-motion replay camera: slower, panning, dramatic (Cinemachine)
- [x] Ponytail audit (`/ponytail-audit`) of the gameplay and look code: report ranked findings to David, then add the ones he picks as fix items
- [x] Audit fixes (David picked all 8): bomb-kill keeps the boss replay; her shots keep flying to the horizon in the death replay; enemies keep aiming at her while she's down; high score saved when the app is paused or closed; test framework + play-mode tests for the run flow; drop unread counters, stale comments, duplicate shot check

## Phase 3 — Mobile
- [x] Portrait safe-area layout, on-screen bomb and pause buttons
- [x] Android build (APK) and Device Simulator check on common phone shapes
- [x] Install and test on a real Android phone: controls feel, pause on leaving the app, saves
  - Done 2026-12-24: installed over USB on David's moto g stylus (2026) (Android 16, 1220×2712, up to 120 Hz) and it runs; the build is `unity build . --profile Android --output Builds/BounceStorm.apk` (profile `Assets/Settings/Build Profiles/Android.asset`), installed with the `adb` in Unity's bundled SDK. Controls: "dragging feels alright" (he wants a sensitivity setting, see Phase 3b). Looks: "really good". Pause on leaving the app and the high score surviving a close and reopen both hold (David).
- [x] Hold 60 fps on the phone (profile, optimize)
  - Done 2026-12-24: the game was locked at 29.9 fps because nothing set a target (Android defaults to 30); `Application.targetFrameRate = 60` in `GameSession.Awake` gives 58.3 to 58.7 fps on the moto g stylus 2026 (Adreno 710, Vulkan, 1220×2712): frames 16.7 ms with about 1 in 40 doubled to 33.4 ms, GPU 14 to 15 ms, scripts under 1 ms, 170 to 400 draw calls, 64k to 173k triangles. Measured with the game sitting untouched; the log of David's run up to the boss was lost (logcat's buffer rolled over), so the numbers under heavy fire are unknown. David played it: "bullet patterns are all good", and 40 fps would still be fine by him. Tools: `DevBuild.Android` (development APK, see its header) and `PerfLog` (development builds only, a `PERF` line every 5 s in `adb logcat -s Unity`); capture logcat to a file during a run next time.
- [ ] Frame rate follows the phone (David 2026-12-24: 30 "shouldn't be the maximum. If you have a better phone, you should be able to run a better game"): today it is capped at 60; let it run up to the display's refresh rate (90/120 Hz) when the phone can hold it, with even frame pacing, and never below what it does now
- [ ] Ponytail audit focused on mobile: per-frame allocations, shader and post-processing cost (keep bloom on mobile?), slow paths; 3:4 tablets see less of the field ahead (width is locked) and the BOMB button covers more of it; the AI-assistant package's shaders end up in the build; the sky shader's pow() warning; the clouds look blocky on the phone (2026-12-24 screenshot); David picks the fixes

## Phase 3b — Phone play-test follow-ups (David, 2026-12-24)
- [x] Remove the INTERNET permission from the Android build (the game is offline; Unity adds it by default and the build has INTERNET + VIBRATE): find what pulls it in, strip it, check with `adb shell dumpsys package com.bouncestorm.game`
  - Done 2026-12-24: `Assets/Plugins/Android/LauncherManifest.xml` (custom launcher manifest switched on in Player Settings) removes INTERNET and ACCESS_NETWORK_STATE at the manifest merge; on the phone the build now requests only VIBRATE. The Unity Profiler can't attach over the network with that line in; `PerfLog` over `adb logcat` still works.
- [ ] Hit and pickup sounds: audible feedback when her shots hit, when an enemy dies, when she picks an item up and when she is hit (placeholder sounds we make ourselves or CC0; "a large part of bullet hell is screen management", so the ears must carry what the eyes can't)
  - 2026-12-24, built and on the phone, waiting for David's ears: `Scripts/UI/CombatSounds.cs` adds itself to the stage and plays a tick when a shot lands (`ShotTarget.AnyDamaged`, at most one per 0.06 s), a pop on `Enemy.Killed` and a falling tone on `PlayerHitbox.Hit`; synthesized placeholders like `PowerFeedback`'s pickup blips, which were already in. Play-mode test `CombatSoundsTests` (28/28 pass). Not done: bomb and boss-defeat sounds.
- [ ] Vibrate when the player character is hit (the build already has VIBRATE)
  - 2026-12-24, built and on the phone, waiting for David's hands: `Handheld.Vibrate()` in `CombatSounds.OnPlayerHit`.
- [ ] Settings menu (from pause, later from the title): sound on/off, vibration on/off, and drag sensitivity 1 to 5 where 1 = 1:1 with the thumb and 5 = 2× (saved; default to today's feel)
- [x] Placeholder app icon and name check so David can find the game on the phone (it shows as "BOUNCE STORM" with Unity's default icon); art session makes the icon, final icon stays in Phase 10
  - [x] Art: icon files (2026-12-24): her face, aqua visor and ponytail on a bright-water sunburst, white sticker edge, rendered from the game mesh by `art/blender/build_icon.py` (runs in background Blender); `unity/Assets/_Game/Art/Icon/AppIcon_1024.png` (1024×1024), `AppIcon_Adaptive_Foreground.png` and `AppIcon_Adaptive_Background.png` (432×432, head and ponytail inside the 66 dp safe circle); preview with launcher masks and 48 px sizes: `art/renders/app_icon_v1.png`. Approved by David 2026-12-24 ("I like all of those... definitely age-range-friendly")
  - [x] Code session: assigned in Player Settings by `art/unity/set_app_icon.cs` (default icon + 6 Android adaptive sizes), rebuilt and installed; David 2026-12-24: "icon is updated"

## Phase 4 — Art (Blender, toon-shaded, cute anime)
Started 2026-12-21 after Phase 5 (David's choice: art before Balance 2). Rules: `art/ART_BIBLE.md`; posing and rigging: `reports/Dramatic character posing in Blender.md`.

- [x] Art bible: palette, proportions, toon shading rules (`art/ART_BIBLE.md`, approved 2026-12-21)
- [ ] Player character model + rig, split into steps David approves with renders (source `art/blender/player.blend`, built by scripts in `art/blender/`):
  - [x] Body blockout: ~6 heads tall, athletic, T-pose; toon renders front / side / back next to a head-height scale (v4 approved 2026-12-21: 1.62 m, 6 heads, more muscular, ~15% body fat; `art/renders/player_blockout_v4.png`)
  - [x] Head and hair: face, texture eyes, high whip ponytail (approved 2026-12-21 with a slimmer neck; `art/renders/player_head_v2.png`)
  - [x] Outfit: white crop top and shorts with aqua `#1FD6F0` dots, navy trim, aqua wrist floats, aqua sun visor (approved 2026-12-21 with blonde `#F2C25C` hair and fair `#F4D2B8` skin; `art/renders/player_outfit_v1.png`)
  - [x] Rig 1: Rigify rig fitted to her joints (with ponytail chain); preview meshes bound and a test pose that deforms cleanly (`art/blender/build_player_rig.py`, `art/renders/player_rig_test_v1.png`; inner-thigh weights crease slightly, fix on the game mesh in Rig 4)
  - [x] Rig 2: clean deform skeleton driven by the Rigify controls, made by our own script (no GameRig): `PlayerSkeleton`, 60 bones (budget), Unity HumanBodyBones names, forearm twist bones (upper-arm twist left to Unity's Humanoid twist setting), 4-bone ponytail, breast bones; `art/renders/player_rig_test_v2.png`
  - [x] Rig 3: three power-pose renders (`player_pose_attitude_v2`, `_landing_v3`, `_stance_v1`; stance "literally perfect", hip throw, raised arm and tucked kneeling foot per David 2026-12-21), built by `art/blender/build_player_poses.py`
  - [x] Rig 4a: game mesh at 7,787 triangles and 3 materials (skin + face atlas, hair, outfit atlas), real fingers (thumb + 4, 342 tris a hand), QuadriFlow quad body, skin under the clothes removed; `art/blender/build_player_game.py`, `art/renders/player_game_v1.png`, `player_game_hand_v1.png` (Rig 4b must refit the rig's finger bones to the new hand: `FINGERS` in that script)
  - [x] Rig 4b: rig regenerated with finger bones on the real hand; game mesh skinned to `PlayerSkeleton` (body and outfit weights transferred from the preview body, hands heat-weighted, ponytail chain on the hair, accessories rigid; max 4 bones a vertex, none unweighted); the inner-thigh crease is gone on the quad body (only the shorts hem lifts at a high knee); poses re-rendered as `player_pose_*_game_v1.png`
  - [x] Rig 4c: `unity/Assets/_Game/Art/Characters/Player/Player.fbx` from `art/blender/export_player.py` (one skinned mesh `Player`, 7,787 tris, 3 materials; `PlayerSkeleton` 60 bones with Unity Humanoid names, root `Hips`, T-pose rest, no leaf bones or control rig; 1.65 m; atlases in `Player/Textures/`); re-import check: bones match, max 4 influences, none unweighted, arm test deforms only the arm
  - [x] Unity import: `Player.fbx` rig = Humanoid, avatar from this model, valid, all 52 Humanoid bones auto-mapped by name (twist, breast and ponytail bones stay as extra transforms); Bake Axis Conversion on, no animation, 4 bone weights; `Player_Skin` / `Player_Hair` / `Player_Outfit` on `BounceStorm/Toon` (atlases, outline 2 px) in `Player/Materials/`; preview render `art/renders/player_unity_import_v1.png` (a second copy posed through the Animator's Humanoid bones deforms cleanly). Not yet in a scene or prefab: putting her in the game is the code session's
  - [x] Chin: `CHIN = 1.5` in `build_player_head.py` (jaw tapers less, chin a little forward and down); preview and game heads reshaped in place (weights and face UVs kept), FBX re-exported and reimported (avatar still valid); before/after `art/renders/player_chin_v1.png`
- [x] Jiggle and hair physics bones (toned down, cute): `Scripts/Art/SpringBones.cs` (our own, no package: 60 Hz substeps on scaled time so it slows with the slow-mo, per-link swing cap, sphere colliders); `Player_Model.prefab` = `Player.fbx` + two springs: ponytail (stiffness 10, drag 0.4, 15 deg a link, head and upper-chest colliders; trails a dash, settles in about 0.4 s) and chest (stiffness 22, drag 0.3, capped at 6 deg); recipe scripts in `art/unity/`, filmstrip `art/renders/player_springs_v1.png`. The code session swaps the player ship for `Player_Model` and calls `ResetPose()` after a teleport
- [x] Enemies (one at a time, each: Blender model ≤ 1.5k tris, one vertex-colour toon material, render for David, FBX into `unity/Assets/_Game/Art/Enemies/`, swapped in for the placeholder in its prefab):
  - [x] Saucer drone (spinning rotor): `build_enemies.py` → `enemies.blend`; browser silhouette (violet disc, pink neon band, pink dome, chrome 3-blade rotor) plus a cute single eye facing the player and aqua/sunshine deck bulbs; 1,384 tris; `Art/Enemies/Saucer.fbx` on `Toon_VertexColour`, swapped into `Prefabs/Enemies/Saucer.prefab` (`Visual`, Spinner = `Saucer_Rotor`); renders `enemy_saucer_v1.png` (Blender), `enemy_saucer_unity_v1.png`
  - [x] Flamingo float: browser shapes (striped ring, body, folded wings, tail, S-neck, cream beak with dark tip) plus big anime eyes and blush; ring stripes in hero pink `#FF3D8B` so the body reads apart; 1,314 tris; `Art/Enemies/Flamingo.fbx` swapped into `Prefabs/Enemies/Flamingo.prefab`; renders `enemy_flamingo_v1.png`, `enemy_flamingo_unity_v1.png`
  - [x] Beach-ball turret (spinning ball): browser shapes (violet-and-chrome bowl, chrome ring, twin cannons with sunshine neon muzzles, 6-panel ball with white caps) plus grumpy-cute eyes and brows on the ring; 1,332 tris; `Art/Enemies/BeachBallTurret.fbx` (ball is its own `BeachBall` object) swapped into `Prefabs/Enemies/Beach-ball turret.prefab`, Spinner = `BeachBall`; renders `enemy_turret_v1.png`, `enemy_turret_unity_v1.png`
- [x] Boss 1 model: Admiral Aqua-Zeta (art bible §6), on the shared player body and skeleton; steps David approves with renders (source `art/blender/boss1.blend`, script `art/blender/build_boss1.py`):
  - [x] 1a Head: smug face (half-lidded teal eyes, one brow up, wide closed smile; `art/textures/boss1_face.png`), swept parted bangs, pale-blonde `#F2E3A6` drill twin tails (tight tapering coils) with pink bows, admiral cap (white top, navy band and peak, gold cord, pink heart badge) tilted back; skin `#F0C3A0` on the shared body; head sheets hide the body until the outfit exists; `art/renders/boss1_head_v1.png`
  - [x] 1b Outfit: white racerback one-piece (boy-leg, square scoop front, racer straps, pink `#FF2D95` trim) with a pink heart grid, cropped navy admiral coat worn open (sleeves to mid upper arm, gold trim on every edge), gold fringed epaulettes; cut from the body like the player's clothes; `art/renders/boss1_outfit_v1.png` (hearts are a procedural preview material; the game mesh bakes them in 1d)
  - [x] 1c Battle-ring float: a fat striped `#FF7AC8`/grey inner tube she sits snug in (outer 1.12 m, inner 0.36 m, up to her chest, arms resting above; David 2026-12-22, the browser's was a thin float), 8 white rope handles, dark hull dish with a pink neon rim, two turrets (chrome base + yaw head `Boss1_Turret.L/R` with twin cannons, pink muzzles and lens; origin is the pivot); 5,072 tris; `art/renders/boss1_ring_v2.png`, `boss1_ring_game_v2.png`. Her legs below the tube show from the side: 1d drops them like the browser's seated girl
  - [x] 1d Game mesh: 13,627 tris, 3 materials (`Game_Skin` face atlas, `Game_Hair`, `Game_Gear` atlas with baked hearts + 8 colour patches) in boss1.blend's `Game` collection; body remeshed like the player's (legs below 0.62 m dropped inside the tube, skin under the suit and coat dropped), low hair with drills, garments cut from the low body, cap/bows/epaulettes, ring rebuilt at 32×10 with turrets (pivots kept); `art/renders/boss1_game_v1.png`, `boss1_game_head_v1.png`, `boss1_game_top_v1.png`
  - [x] 1e Skinned to `Boss1Skeleton`: the player's `PlayerSkeleton` (appended from player.blend, Rigify constraints cut) without the ponytail, plus 4-bone chains `TwinTailL1-4`/`TwinTailR1-4` down the drills; body/suit/coat/epaulettes/head weights transferred from the player's rig, heat-weighted hands, drills blended down their chains, cap and bows rigid to Head; ring and turrets stay rigid props; 0 unweighted verts, ≤ 4 influences; pose test `art/renders/boss1_pose_test_v1.png`
  - [x] 1f Intro power pose (`intro_pose()`: "Fleet, open fire!" index finger thrown at the player, other hand at the cap brim, chin up, head tilted, drills flared) `art/renders/boss1_intro_v1.png`; `Boss1.fbx` (Boss1Skeleton rest pose, all 64 bones; one skinned mesh `Boss1_Mesh` 9.9k tris, 3 materials; rigid Ring/TurretBase/Turret 3.7k tris) → Humanoid avatar, 52 bones mapped by name (Unity's auto-map skips the lower legs, `art/unity/import_boss1.cs`); `Boss1_Model.prefab` (`make_boss1_prefab.cs`: turret yaw pivots `Yaw.L/R`, resting arms saved on the bones, spring bones on the drills and chest); `swap_boss1.cs` puts it in `Boss.prefab` at the browser size (×10.27, ring at the origin), Turrets = yaw pivots, Rider = Boss1Skeleton, placeholder kept switched off; renders `boss1_unity_v1.png`, `boss1_unity_game_v1.png`. Stages 2 and 3 show Aqua-Zeta too until their models exist (Phase 8); the tint arrays still point at the hidden placeholder
- [x] Islands, palms, props: the browser's beach scenery (index.html `ISL`, `mkPalm`, props, floats) as toon models, steps David approves with renders (source `art/blender/scenery.blend`, script `art/blender/build_scenery.py`):
  - [x] a Islands: the three browser dunes at their sizes (7×10.5×2.4, 7.5×10×2.2, 3×3.6×1.4) with the browser's height formula so palms and props still stand on the sand; sand `#F2DEAE` with a darker wet ring at the waterline and a skirt under it; rounded two-tone grass patches around the palm spots with grass tufts; the browser's rocks (lilac-grey, lighter tops); starfish and shells for close-ups; one vertex-colour material (Toon_VertexColour in Unity), 1.9k–2.1k tris each; `art/renders/islands_v1.png`, `islands_close_v1.png`
  - [x] b Palms: the browser's palm (`mkPalm`: curved trunk 0.4→0.2 thick leaning 1.7 out over 6.1 high, 9 fronds at its angles, 3 coconuts) as a toon model: banded trunk swelling at each ring (two warm browns), fronds with sawtooth leaflets, a light midrib and a darker underside, coconuts; `Palm` > `Palm_Crown` > `Palm_Frond1-9`, each frond its own object pivoting at the crown, ready to sway; 1.5k tris; planted at the browser's 5 spots (scale and turn) on the preview islands; `art/renders/palm_v1.png`, `palms_islands_v1.png`
  - [x] c Props and floats, the browser's at its sizes and spots: pink/white striped umbrella on a chrome pole with a finial (280 tris), yellow/blue towel with a rolled end (100), six-gore beach ball (168), volleyball net with real cords and a white top band (164), red buoy with a white band and its lamp as a child `Buoy_Lamp` for the blink (428), swim rings in aqua, sunshine and pink (480 each); origins at their feet; `Props` collection in scenery.blend; `art/renders/props_v1.png`, `props_close_v1.png`
  - [x] d Into Unity (David 2026-12-22): 12 FBXs in `Art/Scenery/` (`export_all()`, axis conversion on Unity's side so the palm's crown/frond hierarchy survives) on Toon_VertexColour (`art/unity/import_scenery.cs`); `art/unity/swap_scenery.cs` replaces the procedural sand, palms, umbrella, towel, ball, net, rocks, buoys and swim rings under `Scenery` in `Stage.unity` at the browser placements the scene already had, each model in a wrapper with the placement and a z-mirror; buoy lamps re-linked so they still blink; refuses to run on unsaved scene changes and is safe to rerun; `Scenery.cs` unchanged; renders `art/renders/scenery_unity_island1_v1.png`, `scenery_unity_island2_v1.png`, `scenery_unity_game_v1.png`
- [ ] Character animation so nobody stands in a saved pose (David 2026-12-24: "not just T-posing the entire time"); art session, clips made in Blender on the shared skeleton and imported as Humanoid clips:
  - [x] Player: idle bob on the hoverboard, lean left/right with movement, hit flinch, defeat
    - Done 2026-12-24 (waiting on David's look at the filmstrip): `art/blender/build_player_anims.py` (on the shared kit `anim_kit.py`; runs in background Blender, saves nothing to player.blend) → `Art/Characters/Player/Animations/Player@Idle|LeanLeft|LeanRight|Hit|Defeat.fbx` (skeleton only, 30 fps); surf stance, left foot forward, chest to her right, eyes ahead; Idle and both leans are 2 s loops on the same bob so they blend by movement (left/right are HER left/right: left = heel-side lean); Hit is 0.5 s and starts and ends on Idle's first frame; Defeat is 1.4 s and holds its last frame. Filmstrip `art/renders/player_anims_v1.png` (the purple board is a stand-in for the render only: there is no hoverboard model yet)
  - [x] Boss 1: idle in the ring, intro power pose (from `intro_pose()`), hit, defeat
    - Done 2026-12-24 (waiting on David's look at the filmstrip): `art/blender/build_boss1_anims.py` → `Art/Characters/Boss1/Animations/Boss1@Idle|Intro|Hit|Defeat.fbx`; Idle is a 3 s loop (smug sway, arms on the tube as the prefab's resting pose, right hand drumming); Intro is 2.2 s (wind-up, snaps past and settles into `intro_pose()`, holds); Hit 0.45 s back to Idle's first frame; Defeat 1.6 s (recoil, arms up, slumps over the tube, holds). Filmstrip `art/renders/boss1_anims_v1.png`
    - Unity: `art/unity/import_anims.cs` imports all nine as Humanoid clips named `Player_Idle` … `Boss1_Defeat` on each model's own avatar (root position and rotation baked into the pose, loops flagged); `art/unity/preview_anims.cs` samples each on the `*_Model` prefab in a preview scene: all play, loops close, root stays put (`art/renders/player_anims_unity_v1.png`, `boss1_anims_unity_v1.png`). Spring bones (ponytail, drills, chest) are not keyed. Known: Unity warns that a discarded scale curve sits on `LeftUpperLeg` in Player Hit and Defeat (harmless)
  - [ ] Code session: Animator controllers and the hooks that drive them (after the player model is in the game)
- [ ] Jiggle physics, next level (David 2026-12-24): softer, more human secondary motion than one spring bone per area, still toned down and Teen 12+
  - [x] Deep research report on how Japanese studios do it → `reports/Jiggle physics research.md` (2026-12-24, with sources; its claims about our setup are not yet checked on the phone)
  - [x] David picks an approach: **option 1, soft bones across the body** (2026-12-24). This also approves the player going from 60 to 69 bones (boss 64 to 66), over the art bible's 60: update `art/ART_BIBLE.md` when the bones go in. Steps and starting values are in the report's "Steps for each option".
  - [x] Where it runs (David 2026-12-24): soft-body jiggle **only on the boss and in player close-ups** (replays, victory and other close shots). Off for the player during normal play: too hectic to see, and it saves work. Her ponytail keeps moving everywhere (hair is her identity, GAME_DESIGN.md).
  - [x] Smooth slow-mo springs (2026-12-24): `SpringBones.cs` still steps at 60 Hz of game time, but draws the pose blended between the last two steps, so the bones move on every frame in 0.2x to 0.25x replays; same swing and settings. Measured in the Editor on `Player_Model.prefab`; not yet watched on the phone
  - [ ] Step 1, art: inner fat layer and softness map in `player.blend` (a Blender guide, not a mesh on the phone); 9 player soft bones (hips, thighs, calves, upper arms ×2, belly) painted from the map, weights copied to the game body and clothes; limit-pose renders for creases and skin showing through; re-export the player, then the boss's 2 upper-arm bones
    - In player.blend 2026-12-24 (renders `art/renders/player_softness_map_v1.png` and `player_soft_limits_v1.png`, approved): `art/blender/build_player_soft.py` builds `Player_FatLayer` (collection Guides; sculpt it to make an area softer or firmer, then rerun), stores the gap as `softness_mm` on the preview body, adds 9 end bones to `PlayerSkeleton` (69): `SoftThighL/R`, `SoftCalfL/R`, `SoftHipL/R`, `SoftArmL/R`, `SoftBelly` (bone Y points out of the body, Z along the limb), and weights them at up to 70% on the preview body, preview clothes, `Game_Body` and `Game_Outfit` (4 bones a point kept). With every bone at its limit (thighs 10 mm, hips 8, belly 6, arms 6, calves 5) skin moves up to 7 mm, edges stretch up to 12%, and cloth slips against skin by about 1 mm. Rerun the script after `build_player_rig.rebuild()` or `build_player_game.skin()`
    - Exported 2026-12-24 (David: "it all looks good and complete to me"): `Player.fbx` has 69 bones, same 7,787 triangles, at most 4 weights a point. In Unity the Humanoid avatar is valid, none of the `Soft*` bones was taken as a human bone, and they sit under the right parents in `Player_Model.prefab`. The five player clips were rebuilt on the new skeleton (`Soft*` bones are never keyed) and all nine clips import and play as before (`art/unity/import_anims.cs`, `preview_anims.cs`)
    - Still to do: the boss's 2 upper-arm bones and her re-export
  - [ ] Step 2, code: slide mode in `SpringBones.cs` (position offset, tighter inward limit, slight squash, scaled to character size) with per-area settings; the player's soft bones rest during play, fade in when a close-up starts and out when it ends (`ReplayDirector.Started` / `Ended`), the boss's stay on; off switch for posed moments; measure on the phone with springs off, then on (GPU is already 14 to 15 ms of the 16.7 ms frame)
- [x] Fix the ponytail strand that doesn't follow the ponytail bones when the tail swings far (found making the icon, on both the preview and game meshes; David 2026-12-24: "we will fix that"): reweight it in `player.blend`, re-export `Player.fbx`, check it under the spring bones in Unity
  - Done 2026-12-24, approved by David ("Looks right"; `art/renders/player_ponytail_fix_v1.png`). Cause: `fix_hair_weights()` in `build_player_rig.py` decided vertex by vertex, so the outer side of the thick clumps (further than 8 cm from the bone chain) stayed pinned to the head. Now each hair clump is taken whole. Both hair meshes reweighted, `Player.fbx` re-exported (same 7,787 triangles, 60 bones, at most 4 weights), and a hard dash under the spring bones in Unity shows no stray strand (`art/renders/player_ponytail_springs_v1.png`)
- [x] Remind David: get the Android phone for Phase 3's waiting items, then do those before Phase 6 (reminded 2026-12-22; the items themselves stay open in Phases 1 and 3)

## Phase 5 — Feature: power-ups
- [x] Power-up drops from enemies (P power, point gems, rare bomb; -1 level and a small P scatter on death)
- [x] Shot upgrade levels: at least 10 shot variants, growing from a basic spread to a screen-filling "bullet-hell maker" storm
- [x] Power-up feedback (sound, flash, UI)
- [x] Power-up models in Blender (P, gem, bomb items), exported as FBX. David's choice: do this before Phase 4, in a Blender session (needs Blender open with the MCP add-on). Make them look sick, cute arcade style:
  - **P coin** (power): hot pink `#FF3D8B` coin with a white rim and a raised white "P" on both faces, about 1.9 m across. In game it stands upright, faces the camera and rocks ±35°, so the front face points **-Y in Blender** (+Z in Unity).
  - **Gem** (points): sunshine yellow `#FFE14D` faceted jewel, about 1 m. Spins around the vertical axis, so it must look good from every side.
  - **Bomb item**: white ball about 1.8 m with a pink band and a pink "B" (or a little fuse), also spins around the vertical.
  - Read at about 40 px on a phone from the tilted top-down camera: bold silhouettes, flat base colors per material slot (the Unity `Toon.shader` does the shading and outline). At most 800 triangles and 2 materials each (art-bible prop budget). Origin at the centre.
  - Files: source `art/blender/pickups.blend`, renders in `art/renders/`, export FBX (Apply Transform, Forward -Z, Up Y, 1 unit = 1 m) to `unity/Assets/_Game/Art/Pickups/Pickup_Power.fbx`, `Pickup_Gem.fbx`, `Pickup_Bomb.fbx`.
  - Done 2026-12-09: rebuilt by `art/blender/build_pickups.py`, exported by `art/blender/export_pickups.py`. Our own rounded P and B glyphs (no font). Gem made taller and pointier (0.92 m wide x 1.24 m tall) so it never reads as a round bullet. Tris: coin 558, gem 80, bomb 642. Renders: `art/renders/pickups_v2_*.png`.
- [x] Power-up models: Unity hookup (needs the Unity editor open). In `Stage.unity`, the `Pickups Manager` has three inactive templates (`Template Power`, `Template Gem`, `Template Bomb`) built from primitives and TextMeshPro letters. Replace their children with the FBX models in `Assets/_Game/Art/Pickups/`. Material slots in the FBX: coin = HotPink + White, gem = Sunshine + SunshineLight (`#FFF6B8`, make a new `Toon_SunshineLight` from `Toon.shader`), bomb = White + HotPink. Use the existing toon materials (`Toon_HotPink`, `Toon_Sunshine`, `Toon_White` in `Assets/_Game/Materials/`); don't let the FBX import its own materials. Keep the templates inactive and about the same size. Pickups share colours with the enemy bullets, so they must stand out by shape and outline: if they blend in, give their materials a thicker outline. Check in play mode with a capture of drops, then run the play-mode tests (22 pass now).
  - Done 2026-12-10: templates now hold the FBX models (shadows off, like before); FBX material slots remapped onto `Toon_HotPink`, `Toon_White`, `Toon_Sunshine` and the new `Toon_SunshineLight`; animation, camera and light import off. In-game capture: `art/renders/pickups_ingame_unity.png`. They read apart from the bullets (solid shapes with dark outlines vs. glowing outline-less blobs), but the outlines look thin and broken at phone size: outline width left unchanged for David to judge on the phone. 22/22 play-mode tests pass.

## Phase 6 — Feature: playable characters
- [ ] Character select screen
- [ ] Character 2 with her own shot and bomb
- [ ] Character 3 with her own shot and bomb

## Phase 7 — Game shell and modes
- [ ] Title, pause and game-over screens
- [ ] Arcade mode: endless stage loop, high score
- [ ] Campaign mode: numbered stages, unlocks
- [ ] Sound effects; music placeholders (licensed music later)
- [ ] Boss taunt lines: classic anime and game homages (no exact copyrighted lines)

## Phase 8 — Feature: more stages and bosses
- [ ] Bosses 2 and 3 (models + patterns)
- [ ] New stage location beyond the beach
- [ ] More enemy types

## Phase 9 — Feature: story and dialogue
- [ ] Dialogue box system (portraits + text)
- [ ] Pre-boss chats for each boss

## Later — Costumes (last feature or a future update; see GAME_DESIGN.md "Costumes")
- [ ] Costume system: same silhouette, new pattern and palette per character
- [ ] Earned themed sets wearable by the whole cast (Lifeguard Duty, Night Surf, Festival)

## Phase 10 — Store release
- [ ] Decide monetization (none / ads / purchases / paid)
- [ ] Final name, app icon, screenshots, store listing
- [ ] Privacy policy page
- [ ] Age-rating questionnaires (target Teen 12+)
- [ ] Google Play developer account ($25) + internal test track
- [ ] Apple developer account ($99/yr) + iOS build via Mac or Unity cloud build
- [ ] Jiggle tune-up, late in development (David 2026-12-24; needs Phase 4's soft bones first): add `Kick(direction, strength)` to `SpringBones.cs` and fire it on boss damage, and on hits and bombs in close-ups, delayed with distance from the impact; compare Mobile skin weights 2 vs 4 bones on the phone (looks and GPU time); final feel pass on the per-area settings with David
- [ ] Chest softness check, late in development (David 2026-12-24: the chest bones "look fine for now, we can do that later if needed"): the chest is not in the fat layer, so `LeftBreast` / `RightBreast` keep their hand-set weights. Look at the chest next to the nine soft bones in a close-up; if it reads stiffer or stronger than the thighs and arms, add a chest area to `AREAS` in `art/blender/build_player_soft.py` (about 6 mm, never more than the thighs), reweight the two bones from it, render limit poses and re-export
- [ ] Ponytail audit before release: bugs and risks (save data, purchases if any, pause/focus loss mid-run, edge cases); fix what David picks
- [ ] Submit to both stores
