# BOUNCE STORM — Project Checklist

This file is the project's memory. Read it at the start of every session.
Rule: one item at a time. Finish it, tick it, commit, then start the next one.

## Decisions so far
- Goal: release on Google Play and the Apple App Store.
- Engine: Unity with URP (the Universal Render Pipeline, which runs well on phones). Art made in Blender and imported as .fbx files.
- `index.html` = the original browser version. It's the reference for gameplay; leave it as is.
- Local project folder (David's PC): `C:\Users\david\OneDrive\Desktop\BOUNCESTORM`
- Commits are made under the alias **brandy**.

## Phase 0 — Setup
- [x] Put the browser version in the repo (`index.html`)
- [ ] Clone this repo into the local folder (`git clone` into `C:\Users\david\OneDrive\Desktop\BOUNCESTORM`)
- [ ] Install Unity Hub and a Unity 6 LTS editor with the Android and iOS build modules
- [ ] Create an empty Unity URP project in `unity/` and add a Unity `.gitignore`
- [ ] Add the Unity project to this repo and push

## Phase 1 — Port gameplay (placeholder shapes, no art yet)
- [ ] Player movement with touch drag (and keyboard for testing)
- [ ] Player shooting (spread shot and focus shot)
- [ ] Enemy bullets and hit detection
- [ ] Enemy waves (3 enemy types)
- [ ] Boss with 3 phases and its bullet patterns
- [ ] Score, chain multiplier, bullet-graze bonus, bomb gauge
- [ ] Bomb, lives, game over, high score save
- [ ] Easy and Arcade modes

## Phase 2 — Mobile
- [ ] Portrait screen and safe-area layout (phone notches)
- [ ] On-screen bomb and pause buttons
- [ ] Hold 60 fps on a mid-range Android phone
- [ ] First Android test build on a real phone

## Phase 3 — Art (Blender)
- [ ] Player character model and rig
- [ ] Jiggle and hair physics bones
- [ ] 3 boss characters
- [ ] Enemies: saucer, flamingo, beach-ball turret
- [ ] Islands, palms and props
- [ ] Water, sky and the day/sunset/night looks

## Phase 4 — Polish
- [ ] Sound effects and music
- [ ] Title, pause and game-over screens
- [ ] Slow-motion replay camera

## Phase 5 — Store release
- [ ] Choose the age rating (the content is suggestive, so expect a Teen or Mature rating) and check it against both stores' rules
- [ ] Privacy policy page
- [ ] App icon, screenshots and store listing text
- [ ] Google Play developer account ($25) and an internal test release
- [ ] Apple developer account ($99 a year); iOS builds need a Mac or Unity Cloud Build
- [ ] Submit to both stores
