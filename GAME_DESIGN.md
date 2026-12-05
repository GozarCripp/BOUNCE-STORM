# BOUNCE STORM — Game Design Notes

Answers from the planning interview (2026-12-05). This is the source of truth for what we're building.
Change it only when David decides something new.

## Pitch
A cute anime vertical shoot-'em-up set at the beach, for Android and iOS. Inspired by classic Japanese shmups.
"BOUNCE STORM" is a working title; we pick the final name later.

## Tone and rating
- Aim for a **Teen (12+)** rating: cute, not sexy, with wide age appeal.
- Anime-girl look: big expressive eyes, swimwear, playful.
- Keep the jiggle and hair physics, but **toned down** to a cute bounce. No camera close-ups on bodies.

## Look
- **3D toon-shaded**: cel shading with outlines, made in Blender and imported as .fbx.
- **Water: keep it as close to the browser version as possible.** David loves it. Port the shader to Unity (Shader Graph or HLSL).
- Keep the day / sunset / night stage looks.

## Gameplay
- The browser version (`index.html`) is the gameplay reference: waves, then a boss with 3 phases, bomb, chain multiplier, graze bonus, bomb gauge.
- Modes: **Easy** and **Arcade**, clearly separate. Easy = bigger hitbox, continues.
- Play: **short arcade runs** (endless stage loop, chase the high score) **and** a **campaign** of numbered stages.
- Controls: **drag anywhere** (relative movement), **auto-fire**, plus on-screen bomb and pause buttons. Keyboard works in the editor for testing.

## Must keep from the browser version
- Water (as is)
- Jiggle and hair physics (toned down)
- Slow-motion replay: **slower, with more panning, more dramatic** (bombs, deaths, boss kills)
- Day / sunset / night stages
- Boss taunts: references to classic and deep-cut anime and video games. Write them as parodies or homages, not exact copyrighted lines or trademarked names.

## New features (in this order; levels and chats last)
1. Power-ups
2. Playable characters (each with her own shot and bomb)
3. More stages and bosses
4. Story / dialogue chats before bosses

## Tech
- Unity **6.6**, URP, 3D template. Android first (David has an Android phone). iOS later via a Mac or Unity cloud build.
- **Offline only** for v1. Local high scores, no accounts or servers.
- Monetization: **undecided**. Build the game first; no ads or purchases in v1 code.

## Team and assets
- David + Claude. Friends may join later: licensed music, and commissioned art turned into assets.
- Keep license files and receipts for any bought or licensed asset in `licenses/`.

## How we work
- One TODO item at a time (see `TODO.md`). Claude Code on David's PC does the Unity work and reads `CLAUDE.md`.
- Commits are made under the alias **brandy**.
- Local folder: `C:\Users\david\OneDrive\Desktop\BOUNCESTORM`
