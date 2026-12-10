# BOUNCE STORM — handoff for the next session (2026-12-09)

Read `CLAUDE.md`, `GAME_DESIGN.md` and `TODO.md` first; this file only says where things stand right now.

## Done in the last session
- **Power-up models** (P coin, gem, bomb item) built in Blender and exported as FBX into `unity/Assets/_Game/Art/Pickups/` (commit `64bfccb`). Rebuild with `art/blender/build_pickups.py`, re-export with `art/blender/export_pickups.py`. Renders in `art/renders/pickups_v2_*.png`. Not yet seen inside Unity.
- **Design decisions** written into `GAME_DESIGN.md` (commit `a42d350`): strong, independent heroines; **5.5–6.5 heads, athletic** (mandatory); hair = main identity; pose-driven drama; four approved concept pitches (player + 3 bosses); costumes as a late feature; **free and open-source tools only** until paying is truly needed.
- **Reference study** of David's 16 images: findings and pitches in `art/ART_BIBLE.md` §7. The images are in `art/reference/` (git-ignored: other people's work and photos of real people; never commit them).
- **Deep research: posing humanoids in Blender** → `reports/Dramatic character posing in Blender.md` (notes in `research_notes/Dramatic character posing in Blender/`). Covers Rigify + free GameRig converter for Unity Humanoid, FBX settings, pose theory checklist, anime power-pose staging and camera numbers, Teen-safe framing house rules, Blender Pose Library and pose scripting, free references and their licences.

## Waiting on David
1. **Art bible OK:** `art/ART_BIBLE.md` is a draft, deliberately **not committed**. Commit it (as part of the Phase 4 "Art bible" item) only after David says yes.
2. **Slow-mo posing vs. rating:** David asked for "pin-up poses on the slo-mo". The design doc keeps Teen 12+ and "no camera close-ups on bodies", so it currently says dramatic power poses framed on face and whole pose. Changing that means changing the target rating: David's call.
3. **Pickup feel in game:** after the Unity hookup, check the pickups stand out against the bullets (same pink / yellow / white colours; they differ by shape and outline).
4. David will review the generated assets and may suggest more pitches.
5. **Patent flag from the posing research:** PopCap holds a patent on zooming in on the ball with slow motion near the last target (Peggle's finale). Before we ship a "zoom + slow-mo on the final hit" finisher, David should get that checked. Our boss-kill slow-mo replay is different in kind, but don't copy that exact mechanic.

## Next steps, in order
1. **Phase 5: "Power-up models: Unity hookup"** (needs the Unity editor open; details are in that TODO item). Swap the FBX models into the `Pickups Manager` templates in `Stage.unity`, make `Toon_SunshineLight`, capture drops in play mode, run the play-mode tests (22 pass).
2. Then the rest of the TODO in order. Phase 4 (art) starts after Phase 5, beginning with the **Art bible** item (needs David's OK above).
3. For Phase 4 character work: follow the posing report. Suggested pipeline from it: MPFB (CC0) or hand-made base → Rigify → GameRig (GPL) for a clean Unity Humanoid skeleton → UniVRM SpringBone (MIT) for hair/jiggle in Unity. Verify each tool's licence and current version before relying on it. Test on one character first: GameRig export with hair/skirt chains through Unity 6 Humanoid, UniVRM compiling on our Unity 6 version (one user reported errors), stepped "on twos" clips surviving Unity's keyframe compression.

## Paste-ready prompt for the next session
```text
Read CLAUDE.md, GAME_DESIGN.md, TODO.md and NEXT_SESSION.md first.
Do the first unticked TODO item that NEXT_SESSION.md lists under "Next steps" (the Phase 5 power-up Unity hookup), unless I say otherwise.
Unity is open on the project; drive it with the unity CLI as CLAUDE.md says. Blender is open with the MCP add-on if you need it.
art/ART_BIBLE.md is still a draft waiting for my OK: don't commit it. Never commit art/reference/.
When it works, tick it, commit as brandy and push, update NEXT_SESSION.md, then stop and report.
```
