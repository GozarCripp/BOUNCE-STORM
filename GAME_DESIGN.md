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
- The heroines are **strong, independent bullet-hell badasses** (David, 2026-12-09). Attitude lives in **stance and pose, drama and class**, not in skin.
- Slow-motion replays end on a **dramatic power pose**, in the spirit of over-the-top anime "menacing" close-ups: the camera frames the face and the whole pose, never body parts.

## Look
- **3D toon-shaded**: cel shading with outlines, made in Blender and imported as .fbx.
- **Water: keep it as close to the browser version as possible.** David loves it. Port the shader to Unity (Shader Graph or HLSL).
- Keep the day / sunset / night stage looks.
- **Proportions: 5.5 to 6.5 heads tall, athletic and fit** (mandatory, David 2026-12-09). Fit heroines, not pin-ups.
- **Hair is the main identity:** one big shape readable from above, with secondary motion.
- **Two colours plus one accent per character** by default (more only when a design needs it). **One signature accessory** above the waist, where the camera sees it.
- **Swimwear is sporty:** crop tops, racerbacks, one-pieces, shorts, skorts, full-coverage bottoms; trims, stripes and patterns carry the glamour.
- Bosses get a **draped layer and an aura** (coat, sarong, cape-towel) for stage presence.
- Art rules in detail: `art/ART_BIBLE.md`. Reference images David chose are kept locally in `art/reference/` (never committed); we take principles from them, never a character's design or a real person's likeness.

## Cast (original characters, concept pitches approved 2026-12-09)
- **Player:** cheerful, fearless rookie; compact sprinter build. Golden-blonde `#F2C25C` high ponytail with a long whip; fair skin `#F4D2B8`. White sport crop top and shorts with aqua `#1FD6F0` dots, navy trim, aqua wrist floats. Signature: aqua sun visor. Rides a hoverboard.
- **Boss 1, Admiral Aqua-Zeta:** smug pop-idol fleet commander. Huge drill twin tails make a wide silhouette. White racerback one-piece with pink `#FF2D95` hearts, short navy admiral coat on the shoulders, gold epaulettes. Signature: admiral cap with a heart badge.
- **Boss 2, Captain Coco-Bomba:** laid-back powerhouse who laughs while firing; tallest and most muscular, deep skin, black hip-length hair like a cape. Green `#7CFF4F` and black striped rash-guard crop top and board shorts, orange sarong at one hip. Signature: coconut-shell bandolier.
- **Boss 3, Lady Lifeguard 9000:** deadpan, by-the-book rescue android; tall vertical silhouette, red hair in one sleek high tail, seam lines on the limbs. Yellow `#FFE14D` high-neck one-piece with a white chest band and hip panels, red float pack. Signature: glowing visor-shades and an oversized whistle.
- Bosses sit in inflatable battle-rings with turrets, as in the browser version.

## Costumes (later: last feature, or a future update)
- **Same silhouette, new skin:** a character's hair shape and signature accessory never change; costumes swap pattern and palette (dots become stars, hearts become anchors).
- **Earned themed sets:** beating bosses and stages earns themed sets (for example Lifeguard Duty, Night Surf, Festival) that every character can wear in her own colours.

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
- **Free and open-source tools and assets only** until we absolutely need to pay (David, 2026-12-09). Blender, Rigify and free Unity packages first; ask David before anything paid.

## Team and assets
- David + Claude. Friends may join later: licensed music, and commissioned art turned into assets.
- Keep license files and receipts for any bought or licensed asset in `licenses/`.

## How we work
- One TODO item at a time (see `TODO.md`). Claude Code on David's PC does the Unity work and reads `CLAUDE.md`.
- Commits are made under the alias **brandy**.
- Local folder: `C:\Users\david\OneDrive\Desktop\BOUNCESTORM`
