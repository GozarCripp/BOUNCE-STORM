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
- [ ] Balance pass on the phone: staying in the middle and wiggling beats the waves too easily (David's play-test). Ideas: waves from the sides and from behind, enemies that sweep the centre, aim that leads her movement, denser fire later in a stage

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
- [ ] Install and test on a real Android phone: controls feel, pause on leaving the app, saves (waiting for a phone: skip until David has one; he expects one by the end of Phase 4)
- [ ] Hold 60 fps on the phone (profile, optimize) (waiting for a phone)
- [ ] Ponytail audit focused on mobile (waiting for a phone): per-frame allocations, shader and post-processing cost (keep bloom on mobile?), slow paths; 3:4 tablets see less of the field ahead (width is locked) and the BOMB button covers more of it; the AI-assistant package's shaders end up in the build; the sky shader's pow() warning; David picks the fixes

## Phase 4 — Art (Blender, toon-shaded, cute anime)
- [ ] Art bible: palette, proportions, toon shading rules
- [ ] Player character model + rig
- [ ] Jiggle and hair physics bones (toned down, cute)
- [ ] Enemies: saucer, flamingo, beach-ball turret
- [ ] Boss 1 model
- [ ] Islands, palms, props
- [ ] Remind David: get the Android phone for Phase 3's waiting items, then do those before Phase 5

## Phase 5 — Feature: power-ups
- [x] Power-up drops from enemies (P power, point gems, rare bomb; -1 level and a small P scatter on death)
- [ ] Shot upgrade levels: at least 10 shot variants, growing from a basic spread to a screen-filling "bullet-hell maker" storm
- [ ] Power-up feedback (sound, flash, UI)
- [ ] Power-up models in Blender (P, gem, bomb items), made in this session; the separate art session starts after Phase 5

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

## Phase 10 — Store release
- [ ] Decide monetization (none / ads / purchases / paid)
- [ ] Final name, app icon, screenshots, store listing
- [ ] Privacy policy page
- [ ] Age-rating questionnaires (target Teen 12+)
- [ ] Google Play developer account ($25) + internal test track
- [ ] Apple developer account ($99/yr) + iOS build via Mac or Unity cloud build
- [ ] Ponytail audit before release: bugs and risks (save data, purchases if any, pause/focus loss mid-run, edge cases); fix what David picks
- [ ] Submit to both stores
