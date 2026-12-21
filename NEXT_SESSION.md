# BOUNCE STORM — handoff for the next session (2026-12-10)

Read `CLAUDE.md`, `GAME_DESIGN.md` and `TODO.md` first; this file only says where things stand right now.

## Done in the last session
- **Balance 2** (2026-12-21): crossers and swoopers join the wave mix (see TODO). Camping the middle now gets pushed 2.2x further out and sees 2.6x the close bullets; the dodging camper bot gets hit in 2/10 runs (0/10 before). `WaveSpawner.SideWaves` toggles back to the browser waves for comparison. 27/27 play-mode tests pass.
- **Balance 1** (2026-12-10): leading aim on half the aimed volleys, and a stage "heat" ramp for fire and waves. New `BalanceProbe` play-mode test (explicit, run by name) measures camping: the dodging camper bot is still untouched 6/6 with only 0.06 grazes/s, so the next fix is wave shapes that reach the bottom centre. 24/24 tests pass.
- **Power-up models in Unity** (2026-12-10): the `Pickups Manager` templates in `Stage.unity` now use the FBX models; slots remapped to `Toon_HotPink` / `Toon_White` / `Toon_Sunshine` / new `Toon_SunshineLight`. Capture: `art/renders/pickups_ingame_unity.png`. 22/22 play-mode tests pass. Phase 5 is complete.
- **Power-up models** (P coin, gem, bomb item) built in Blender and exported as FBX into `unity/Assets/_Game/Art/Pickups/` (commit `64bfccb`). Rebuild with `art/blender/build_pickups.py`, re-export with `art/blender/export_pickups.py`. Renders in `art/renders/pickups_v2_*.png`. Not yet seen inside Unity.
- **Design decisions** written into `GAME_DESIGN.md` (commit `a42d350`): strong, independent heroines; **5.5–6.5 heads, athletic** (mandatory); hair = main identity; pose-driven drama; four approved concept pitches (player + 3 bosses); costumes as a late feature; **free and open-source tools only** until paying is truly needed.
- **Reference study** of David's 16 images: findings and pitches in `art/ART_BIBLE.md` §7. The images are in `art/reference/` (git-ignored: other people's work and photos of real people; never commit them).
- **Deep research: posing humanoids in Blender** → `reports/Dramatic character posing in Blender.md` (notes in `research_notes/Dramatic character posing in Blender/`). Covers Rigify + free GameRig converter for Unity Humanoid, FBX settings, pose theory checklist, anime power-pose staging and camera numbers, Teen-safe framing house rules, Blender Pose Library and pose scripting, free references and their licences.

## Waiting on David
1. **Art bible OK:** `art/ART_BIBLE.md` is a draft, deliberately **not committed**. Commit it (as part of the Phase 4 "Art bible" item) only after David says yes.
2. **Slow-mo posing vs. rating:** David asked for "pin-up poses on the slo-mo". The design doc keeps Teen 12+ and "no camera close-ups on bodies", so it currently says dramatic power poses framed on face and whole pose. Changing that means changing the target rating: David's call.
3. **Pickup feel in game:** hooked up. They read apart from the bullets (solid shapes with dark outlines vs. glowing blobs), but the outlines look thin and broken at phone size. Thicker outline on pickups only (a material variant, so enemies keep theirs)? David's call, best judged on the phone.
4. David will review the generated assets and may suggest more pitches.
5. **Patent flag from the posing research:** PopCap holds a patent on zooming in on the ball with slow motion near the last target (Peggle's finale). Before we ship a "zoom + slow-mo on the final hit" finisher, David should get that checked. Our boss-kill slow-mo replay is different in kind, but don't copy that exact mechanic.

## Next steps, in order
1. The balance pass is done: David played Balance 2 and says it "plays very well", so Balance 3 is skipped. Only the phone balance check remains (waits for a phone). Art work for Phase 4 runs in its own session: see TODO Phase 4.
2. Phase 3's phone items still wait for a phone.
3. For Phase 4 character work: follow the posing report. Suggested pipeline from it: MPFB (CC0) or hand-made base → Rigify → GameRig (GPL) for a clean Unity Humanoid skeleton → UniVRM SpringBone (MIT) for hair/jiggle in Unity. Verify each tool's licence and current version before relying on it. Test on one character first: GameRig export with hair/skirt chains through Unity 6 Humanoid, UniVRM compiling on our Unity 6 version (one user reported errors), stepped "on twos" clips surviving Unity's keyframe compression.

## Paste-ready prompt for the next session
```text
Read CLAUDE.md, GAME_DESIGN.md, TODO.md and NEXT_SESSION.md first.
Do the first unticked TODO item unless I name another.
Drive Unity with the unity CLI as CLAUDE.md says (open the project with `unity open` if it isn't running). Blender is open with the MCP add-on if you need it.
art/ART_BIBLE.md is still a draft waiting for my OK: don't commit it. Never commit art/reference/.
When it works, tick it, commit as brandy and push, update NEXT_SESSION.md, then stop and report.
```
