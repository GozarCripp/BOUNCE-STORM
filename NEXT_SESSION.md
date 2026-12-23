# BOUNCE STORM — handoff for the next session (2026-12-22)

Read `CLAUDE.md`, `GAME_DESIGN.md` and `TODO.md` first; this file only says where things stand right now.

> **📱 REMIND DAVID FIRST: the phone.** He gets his Android phone on 2026-12-23. Open the session by asking
> whether he has it. If yes, the phone items come next, before anything else: Phase 3's install and controls
> test, 60 fps and the mobile audit, plus Phase 1's balance check on the phone.
Two sessions have been running side by side: a **code** session (Unity gameplay, follows TODO) and an
**art** session (Blender models in `art/`, then into Unity). Either can pick up from here.

## Where things stand
- **Phases 0, 1, 2 and 5 are done.** Balance 2 "plays very well" (David), so Balance 3 was skipped.
- **Phase 4 art is all modelled and in Unity:**
  - **Player** (`art/blender/player.blend`): 1.62 m, 6 heads, athletic; blonde whip ponytail, aqua-dot crop top
    and shorts; 7.8k tris, 3 materials, `PlayerSkeleton` (60 bones, Unity Humanoid names). `Player.fbx` and
    `Player_Model.prefab` (spring bones on the ponytail and chest) are in `Art/Characters/Player/`.
    **Not yet in the game:** swapping the ship for `Player_Model` is the code session's job, and it is the
    only reason the Phase 4 "Player character" item is still unticked.
  - **Enemies:** saucer, flamingo, beach-ball turret: FBXs swapped into their prefabs.
  - **Boss 1, Admiral Aqua-Zeta** (`art/blender/boss1.blend`): the player's body and skeleton, drill twin
    tails on spring bones, admiral coat, fat striped inner tube with twin turrets; 13.6k tris. `Boss1.fbx` is a
    valid Humanoid; `Boss1_Model.prefab` (turret yaw pivots, resting arms, springs) sits in `Prefabs/Boss.prefab`
    at the browser's size, with the placeholder kept switched off. Intro pose render:
    `art/renders/boss1_intro_v1.png`.
  - **Scenery** (`art/blender/scenery.blend`, `build_scenery.py`): 3 dune islands, palm, umbrella, towel, beach
    ball, volleyball net, buoy with lamp, swim rings; FBXs in `Art/Scenery/` swapped into `Stage.unity` under
    `Scenery` by `art/unity/swap_scenery.cs` (safe to rerun; refuses if the scene has unsaved changes).
    `Scenery.cs` is unchanged.

## For the code session
1. **Pull before saving `Stage.unity`:** the art session changed the scenery in it (commit `529c0e0`).
2. **Player in the game:** swap the ship for `Player_Model` (then tick the Phase 4 player item).
3. **Boss stages 2 and 3 show Aqua-Zeta** until their own models exist (Phase 8): `Boss.prefab` is shared and
   its tint arrays still point at the hidden placeholder, so she keeps her own textures. A per-stage model
   swap in `Boss.cs` would fix it.
4. **Nothing animates the characters yet:** both stand in a saved pose. Their Humanoid avatars are ready for
   clips (idle bob, intro power pose, hit, defeat).
5. **Palm fronds are ready to sway:** `Palm` > `Palm_Crown` > `Palm_Frond1-9`, each pivoting at the crown.
   A small sway script would bring the islands to life.

## For the art session (next, if David wants it before the phone arrives)
- Phase 6 characters 2 and 3 (base body + head/hair + costume + palette, like the player), and the
  character-select poses. Bosses 2 and 3 follow the Boss 1 steps (head, outfit, float, game mesh, skin,
  pose + Unity) when Phase 8 comes.
- Known small art issues: the boss coat's gold front trim is a little jagged on the game mesh, and her
  hearts stretch slightly on her sides. A pink swim ring (`SwimRing_Pink.fbx`) is spare: the browser only
  uses aqua and sunshine.

## How the art pipeline runs
- Blender through the MCP add-on: `ns = {'__file__': r'...\build_x.py'}; exec(open(...).read(), ns)`, then call
  the step functions (each script's header lists them). Renders go to `art/renders/` for David's OK.
- Unity through the `unity` CLI from `unity/`: `unity command script eval --project-path . --file <cs>`.
  Scripts in `art/unity/` import FBXs and build or swap prefabs in **preview scenes** (renders too), so the
  open scene is untouched unless a script says otherwise.
- Gotchas: skinned meshes don't update in a preview-scene `cam.Render()`, so bake them (`BakeMesh()`, then place
  the copy at the renderer's position and rotation at scale 1); nested FBX parts need Unity's
  `bakeAxisConversion` (Blender's `bake_space_transform` breaks children); Unity's Humanoid auto-map skips
  bones on a mesh without legs (map them by name, see `import_boss1.cs`).
- Delete `art/blender/*.blend1` before committing; push with `timeout 600 git push` (the .blend files are big).

## Waiting on David
1. **The phone:** Phase 1's phone balance check and Phase 3's device test, 60 fps and mobile audit all wait on
   an Android phone, and they come before Phase 6. David has it from 2026-12-23: remind him at the start.
2. **Slow-mo posing vs. rating:** David asked for "pin-up poses on the slo-mo"; the design keeps Teen 12+ with no
   camera close-ups on bodies (dramatic power poses framed on face and whole pose). Changing it changes the
   rating: David's call.
3. **Pickup outlines** look thin at phone size: thicker on pickups only? Best judged on the phone.
4. **Patent flag:** PopCap holds a patent on Peggle's zoom + slow-mo near the last target. Get it checked before
   shipping any "zoom + slow-mo on the final hit" finisher; don't copy that exact mechanic.

## Rules that keep coming up
- Never commit `art/reference/` (other people's images and photos of real people); no likeness of real people.
- JoJo-style stances are a subtle nod: original poses only. Teen 12+, sporty full-coverage swimwear, never pin-up.
- Free and open-source tools only; ask David before anything paid or public. Don't change `index.html`.

## Paste-ready prompt for the next session
```text
Read CLAUDE.md, GAME_DESIGN.md, TODO.md and NEXT_SESSION.md first.
Remind me about the phone first (I should have it now); if I do, the phone items come next.
Do the first unticked TODO item that doesn't wait on a phone, unless I name another.
Drive Unity with the unity CLI as CLAUDE.md says (open the project with `unity projects open .` from unity/ if it isn't running). Blender is open with the MCP add-on if you need it.
Never commit art/reference/. Pull before saving Stage.unity.
When it works, tick it, commit as brandy and push, update NEXT_SESSION.md, then stop and report.
```
