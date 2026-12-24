# BOUNCE STORM — Art Bible

Approved by David 2026-12-21. Rules every model follows: player, bosses, costumes, enemies, props.
Posing, rigging and staging details: `reports/Dramatic character posing in Blender.md`.

## 1. Pipeline
- Made in **Blender**, exported as **.fbx** into `unity/Assets/_Game/Art/`.
- Source files live in `art/blender/`, test renders in `art/renders/`.
- Scale: **1 Blender unit = 1 m**. Characters stand on the origin, facing **-Y** in Blender (exports to +Z forward in Unity).
- Export: Apply Transform on, Forward -Z / Up Y, "Only Deform Bones", no leaf bones.
- Unity side uses our own `Toon.shader` (2 light bands, shadow tint, rim, inverted-hull outline).
  Blender materials only need a flat **Base Color** per material slot; shading happens in Unity.
  The Blender preview uses a matching cel setup (Shader to RGB → 2-step ramp + Solidify outline) so renders look like the game.

## 2. Palette
Taken from the browser version and the Unity toon materials, so the 3D game matches what David already likes.

| Role | Hex | Used for |
|---|---|---|
| Outline | `#1B1036` | all outlines (deep violet, never pure black) |
| Shadow tint | `#6B7A9E` | multiplied into the shadow band |
| Hero aqua | `#1FD6F0` / `#52F2FF` | player swimsuit, player shots |
| Hero pink | `#FF3D8B` | UI accents, Boss 1 |
| Sunshine | `#FFE14D` | score, Boss 3, highlights |
| Palm green | `#7CFF4F` | Boss 2, foliage |
| Violet | `#8A5CFF` | enemy accents, night stage |
| Sand | `#F2DEAE` | beach, props |

Skin tones (keep the range, don't make everyone the same):
`#F0C3A0` light · `#E3A97C` medium (player) · `#E8B490` medium-warm · `#B97A52` deep.

Rules: one main costume color plus one accent per character. Saturated, candy-like colors; no muddy browns except hair.
Every character must read on both the day (light blue) and night (dark violet) water.

## 3. Proportions and style
- **Anime heroines, Teen 12+**: big expressive eyes, small nose and mouth, clean rounded shapes; confident, athletic, never pin-up.
- **Height: 5.5 to 6.5 heads tall, athletic and fit** (David, 2026-12-09, mandatory). Readability at phone size comes from hair shape, colour blocking and pose, not from a chibi head.
- **JoJo-style stances are mandatory** (David, 2026-12-21): hero shots, victory, boss intros and slow-mo moments use twisted, S-curved, theatrical power stances (contrapposto pushed hard, counter-twisted chest, splayed hands framing the face, dutch-angle camera). It is the game's swag, but a *subtle* nod: original poses in that spirit, never a copy of a known pose, character or sound effect.
- Head is the biggest read from above: hair shape and color must identify the character on their own.
- Swimwear is sporty and cute (one-piece, tankini, rash guard, board shorts, sporty bikini). No cleavage or camera framing on bodies.
- Bust and hip jiggle: small, cute bounce only. Hair physics is where the motion goes.
- Eyes are texture-based (a swappable eye texture), so expressions are a texture swap, not geometry.

## 4. One base body, many looks
- **One base body + skeleton** shared by the player, the bosses and all playable characters.
  Bosses are the same body scaled up (the browser version scales them ×9 in a battle-ring float).
- Each character = base body + **head/hair mesh** + **costume mesh** + **palette**.
- **Costumes = swappable meshes and palettes on the same skeleton** (see §7 for the decided system).
  Each costume is its own skinned mesh, so it can be swapped in Unity without re-rigging.
- Bones for physics: hair chains (3–8 bones each), ponytail/twin-tail roots, small bust and hip spring bones, swimsuit ruffles; soft-body end bones on thighs, calves, hips, belly and upper arms (`build_player_soft.py`; a standing character gets 9, Boss 1 in her ring gets the 2 upper-arm ones, 66 bones).

## 5. Mobile budgets
| Asset | Triangles | Materials | Bones | Texture |
|---|---|---|---|---|
| Player character | ≤ 8k | ≤ 4 | ≤ 69 (60 + 9 soft-body bones, David 2026-12-24) | one 512² atlas (eyes 256²) |
| Boss (close-up size) | ≤ 15k incl. float ring | ≤ 6 | ≤ 70 | 1024² atlas |
| Enemy | ≤ 1.5k | ≤ 2 | ≤ 10 | flat colors |
| Prop | ≤ 800 | 1 | – | flat colors |

## 6. Cast (from the browser version, original characters)
| Character | Hair | Eyes | Skin | Swimsuit | Pattern |
|---|---|---|---|---|---|
| **Player** | golden blonde `#F2C25C`, ponytail | blue `#3A7BD5` | `#F4D2B8` | aqua `#1FD6F0` | dots |
| **Boss 1 — Admiral Aqua-Zeta** | blonde `#F2E3A6`, twin tails | `#3AA0D5` | `#F0C3A0` | pink `#FF2D95`, ring `#FF7AC8` | hearts |
| **Boss 2 — Captain Coco-Bomba** | black `#1C1420`, long | brown `#5A3A1A` | `#B97A52` | green `#7CFF4F`, ring `#FFE14D` | stripes |
| **Boss 3 — Lady Lifeguard 9000** | red `#B5421F`, long | green `#2F9A5A` | `#E8B490` | yellow `#FFE14D`, ring `#52F2FF` | solid |

Player rides a hoverboard; bosses sit in an inflatable battle-ring with turrets.

## 7. Reference study (2026-12-09)
David's 16 reference images live in `art/reference/` (git-ignored: other people's work and photos of real people, never committed).
We take principles from them, never a character's design, and no face or body from the photos. Several go past Teen 12+; we keep the confidence, colour and stage presence and leave the exposure behind.

What they teach:
- **One colour head to toe + one hot accent** reads as royalty (all-white queen, all-black cat-burglar).
- **A tiny low-poly model reads through three things:** hair shape, two flat colour blocks, gear on hips and thighs.
- **Two saturated colours + a headband,** a jacket worn off the shoulders for width and swagger.
- **A prop or a single pattern/metallic colour as identity** (beach-volleyball characters).
- **Sporty swim sets** (crop top, skort, bold contrast trim, waist tie) are the best direct outfit model.

Style principles:
1. **Athletic heroine proportions,** 5.5–6.5 heads (decided), long legs, strong shoulders and thighs, slightly large head and hands. Fit, not pin-up.
2. **Two colours + one accent per character;** nobody shares a pair.
3. **Hair is the logo:** one big shape seen from above, with secondary motion (ponytail whip, twin-tail swing).
4. **One signature accessory above the waist,** where the tilted camera sees it.
5. **Attitude lives in stance, not skin:** planted feet, hand on hip, chin up, smirk. Bosses face the player like a duel.
6. **A draped layer for width on bosses:** open coat, cape-towel or sarong, for stage presence and cloth motion.
7. **Swimwear rules:** sporty cuts (crop tops, racerbacks, one-pieces, shorts, skorts), full-coverage bottoms; trims, stripes and patterns carry the glamour.

Concept pitches (original; approved by David 2026-12-09, also in GAME_DESIGN.md):
- **Player:** cheerful, fearless rookie; compact sprinter build. Golden-blonde `#F2C25C` high ponytail with a long whip; fair skin `#F4D2B8`. White sport crop top and shorts with aqua `#1FD6F0` dots, navy trim, aqua wrist floats. Signature: aqua sun visor.
- **Admiral Aqua-Zeta:** smug pop-idol fleet commander. Huge drill twin tails make a wide silhouette. White racerback one-piece with pink `#FF2D95` hearts, short navy admiral coat on the shoulders, gold epaulettes. Signature: admiral cap with a heart badge.
- **Captain Coco-Bomba:** laid-back powerhouse who laughs while firing; tallest and most muscular, deep skin, black hip-length hair like a cape. Green `#7CFF4F`/black striped rash-guard crop top and board shorts, orange sarong at one hip. Signature: coconut-shell bandolier.
- **Lady Lifeguard 9000:** deadpan, by-the-book rescue android; tall vertical silhouette, red hair in one sleek high tail, seam lines on the limbs. Yellow `#FFE14D` high-neck one-piece with white chest band and hip panels, red float pack. Signature: glowing visor-shades and an oversized whistle.

Costume system (decided 2026-12-09: option 1, with option 3's earning feeding option 2's themed sets; last feature or a future update):
1. **Same silhouette, new skin:** hair and signature accessory never change; costumes swap pattern and palette (dots → stars). Cheapest, identity never lost.
2. **Themed sets for the whole cast:** Lifeguard Duty, Night Surf (dark neoprene, neon piping), Festival, Retro Sailor; one new mesh layer per set over the shared body.
3. **Earned trophies:** beating a boss unlocks her accessory style for the player (admiral coat, bandolier, visor-shades), mixed in top / bottom / layer / accessory slots.
