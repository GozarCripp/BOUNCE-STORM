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
- [x] Clone this repo into the PC folder (done)
- [ ] Install Claude Code on the PC (desktop app Code tab, or PowerShell installer)
- [ ] Add the Android build module to Unity 6.6 (Unity Hub → Installs → Add modules)
- [ ] Create the Unity 6.6 URP 3D project in `unity/` (`new-unity-project` skill, guided mode) with git and a Unity .gitignore
- [ ] Set the visual baseline: toon shader and outlines, portrait 9:16 camera, URP mobile quality

## Phase 1 — Port core gameplay (placeholder shapes)
- [ ] Drag-anywhere movement + auto-fire (keyboard in editor)
- [ ] Player shots: spread shot and focus shot
- [ ] Enemy bullets, hit detection, bullet pooling
- [ ] Enemy waves: saucer, flamingo, beach-ball turret
- [ ] Boss with 3 phases, its patterns and taunt bubbles
- [ ] Score, chain multiplier, graze bonus, bomb gauge
- [ ] Bomb, lives, game over, local high score save
- [ ] Easy and Arcade modes (Easy = bigger hitbox, continues)

## Phase 2 — Port the look
- [ ] Water shader matching the browser version (top priority, keep it as is)
- [ ] Sky + day/sunset/night stage looks
- [ ] Islands, palms and floating props (placeholders)
- [ ] Bloom/tonemapping post-processing (URP Volume)
- [ ] Slow-motion replay camera: slower, panning, dramatic (Cinemachine)

## Phase 3 — Mobile
- [ ] Portrait safe-area layout, on-screen bomb and pause buttons
- [ ] First Android build on David's phone
- [ ] Hold 60 fps on the phone (profile, optimize)

## Phase 4 — Art (Blender, toon-shaded, cute anime)
- [ ] Art bible: palette, proportions, toon shading rules
- [ ] Player character model + rig
- [ ] Jiggle and hair physics bones (toned down, cute)
- [ ] Enemies: saucer, flamingo, beach-ball turret
- [ ] Boss 1 model
- [ ] Islands, palms, props

## Phase 5 — Feature: power-ups
- [ ] Power-up drops from enemies
- [ ] Shot upgrade levels
- [ ] Power-up feedback (sound, flash, UI)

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
- [ ] Submit to both stores
