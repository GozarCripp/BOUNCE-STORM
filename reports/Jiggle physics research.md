# Jiggle physics research

How Japanese studios make characters move softly, and what BOUNCE STORM should do. Researched 2026-12-24.

## David's decision (2026-12-24)

- **Option 1**, with about 70 bones on the player.
- Soft-body jiggle runs **only on the boss and in player close-ups**, not on the player during normal play. Her hair keeps moving everywhere.
- The kicks, the 2 or 4 bones check and the final tuning move to late in development. The slow-motion smoothing stays with option 1, because the close-ups are the slow-motion replays.

`TODO.md` has the current steps. Where they differ from this report, follow `TODO.md`.

## Short version

- **Studios mostly use many small extra bones, not a simulated layer of fat.** Each bone moves one soft area a little. The closest match to us is *Gakuen Idolmaster*, a mobile game whose characters have bones on the thighs, calves and upper arms that *slide* rather than swing.
- **Your "layer of fat" idea is real.** Film studios work that way. For a phone, the best use is in Blender: the layer decides which areas are soft and by how much, and bones do the moving in the game.
- **Three things hold our motion back today, and new bones alone won't fix them:**
  1. In slow motion the springs update only 12 to 15 times a second, so replays, where softness shows most, look steppy.
  2. The phone setting allows 2 bones per point of skin, although the models were built for 4. That hardens soft blends.
  3. The springs feel body movement only. The browser version also gave them a kick on events, and that is missing.

### Options, best first

| Rank | Option | Result | Work | Phone cost |
|---|---|---|---|---|
| **1** | **Soft bones across the body**, placed with a Blender fat layer | High: thighs, calves, hips, belly and arms all respond | Medium: art and code | Low (estimate) |
| **2** | **Tune-up only**: fix the three problems, add no bones | Medium: smoother and livelier, but the same areas move | Small: code only | Very low (estimate) |
| **3** | **Option 1 plus a soft skin layer in the shader** | Highest in close-ups, little extra in play | Large | Low to medium (estimate) |

**Recommendation: option 1, starting with option 2 as its first step.** You can judge the tune-up on your phone before any art work begins. Keep option 3 for later, only if replay close-ups still look stiff.

No source gave a usable cost for spring bones on a current Android phone, so each step needs a check on yours.

## What we have now

I read the scripts, prefabs and exported models. I did not run the game.

| | Player | Boss 1 |
|---|---|---|
| Skinned mesh | 7,787 triangles, 4,263 points | 9,907 triangles (ring and turrets are separate) |
| Bones | 60 (art bible limit: 60) | 64 (limit: 70) |
| Hair springs | 4-bone ponytail, up to 15° per bone | Two 4-bone twin tails, up to 12° per bone |
| Chest springs | 2 bones, up to 6° | 2 bones, up to 6° |

`Player_Model.prefab` isn't used in any scene or other prefab yet. The boss model is in the game, so her springs are the ones you can have seen on the phone.

**The chest spring's basic feel is fine.** Its settings work out to about 5 bounces a second, dying out in about 0.15 seconds. The tip can move about 9 mm on a life-size body. That is already small and controlled. What's missing is the rest of the body.

**Our springs can only swing.** `SpringBones.cs` rotates each bone around its base and keeps its length fixed. That suits hair. Soft tissue sits on the body and mostly slides and squashes.

**Slow motion is steppy.** The script moves in fixed steps of 1/60 second of *game* time. Replays run at 0.2x or 0.25x speed, so the springs move only 12 or 15 times per real second while the camera moves smoothly.

**The phone drops half the blending.** `QualitySettings.asset` sets the Mobile level to 2 bones per point, and Android uses that level. In a strong test pose, keeping only 2 moved 194 of the player's 4,263 points by more than 2 mm, and the worst by about 20 mm.

**The browser version already did part of this.** In `index.html`, separate springs drive the chest, hips and hair, each with its own speed. Events kick them, and the hips use a mask so that mostly the outer contour moves. Option 1 is a cleaner version of what you already liked.

## How studios do it

- **Confirmed**: from the studio's own slides, blog or interview.
- **Reported**: a journalist's write-up of the studio's talk.
- **Community**: worked out by fans or modders.

| Game | What they do | Evidence |
|---|---|---|
| **Gakuen Idolmaster** (mobile) | 321 bones, about 200 of them helpers. "Swing" bones rotate and "slide" bones shift. Slide bones move the skin on thighs, calves and upper arms. | Reported: [CGWorld](https://cgworld.jp/article/202410-cedec-imas.html) |
| | The skin sway was hard to see at first, so they turned some of the vertical force into sideways force. | Reported: [4Gamer](https://www.4gamer.net/games/778/G077853/20240822037/) |
| **Tekken 8** | Body helper bones went from 34 to 245. A damped spring adds jiggle to glutes, chest, back, shoulders, upper arms, thighs and lower legs. The first version barely showed, so they added a push from the parent bone's motion. | Confirmed: [studio slides](https://speakerdeck.com/bandainamcostudios/cedec2024-tie-quan-8dejin-hua-sitabu-zhu-gu-tosonoying-yong-li-noshao-jie) |
| **Uma Musume** (mobile, Unity) | About 160 bones, just under 20,000 polygons, 2 bones per point. | Reported: [Game Watch](https://game.watch.impress.co.jp/docs/kikaku/1366154.html) |
| | The tail is animated by hand at the base and simulated at the tip. Simulation can be switched off for a posed gesture. | Reported: [Game Watch](https://game.watch.impress.co.jp/docs/kikaku/1366170.html) |
| | Its spring code is said to be a point-and-stick simulation with simple collision shapes. | Community: [port notes](https://github.com/kincsem-labs/DanceLab/pull/14) |
| **Street Fighter 6** | An in-house chain tool has a "Jiggle" setting for shoulders, chest, thighs and calves. Some sway is baked as animation when simulation looks wrong. | Reported: [CGWorld](https://cgworld.jp/article/202410-cedec03-sf6.html) |
| | Harder garments use Havok Cloth. | Reported: [4Gamer](https://4gamer.net/games/635/G063504/20240830070/) |
| **Guilty Gear Xrd** (Arc System Works) | No physics simulation. Artists pose 400 to 600 bones by hand. | Reported: [4Gamer](https://www.4gamer.net/games/216/G021678/20150317055/) |
| | The team changed the engine so bones could stretch separately on each axis. | Confirmed: [interview](https://www.4gamer.net/games/216/G021678/20140714079/) |
| **Dead or Alive** (Koei Tecmo "Soft Engine") | Real collision replaced an invisible wall between left and right. Settings are tuned for each costume. | Confirmed: [Famitsu interview](https://www.famitsu.com/news/201502/12071510.html) |
| | Version 2.0 added hips and thigh contact, tuned by hand. The Vita used a "Lite" version. | Confirmed: [Dengeki interview](https://dengekionline.com/elem/000/001/240/1240827/) |

Koei Tecmo hasn't published how the Soft Engine works inside, so claims that it is a "true soft body" are fan guesses. I also found no first-hand source on sway in Guilty Gear Strive, Dragon Ball FighterZ or the HoYoverse games.

### What they agree on

1. **Fix the pose first, then add the sway.** [QualiArts](https://technote.qualiarts.jp/article/82/), the makers of Gakuen Idolmaster, and [Square Enix](https://www.jp.square-enix.com/tech/library/pdf/CEDEC2023_KD_Unity.pdf) both run sway bones last. (Confirmed)
2. **Simulated motion can be too weak to see.** Two teams hit this and had to boost or redirect it.
3. **Slow motion needs its own handling.** Tekken 8 works out the sway for 1/60 second and spreads it over the slow frames. We need the same idea.
4. **Hero moments get hand control**, by switching simulation off or baking the sway.

## The techniques compared

Costs are my estimates for our characters unless a source is linked.

| Technique | How it works | What it needs | Phone cost | For us |
|---|---|---|---|---|
| **Swing bones** | A chain lags behind and swings back | A row of bones, a few collision spheres | Very low | Keep for hair |
| **Slide bones** | One bone shifts a few millimetres and springs back | One end bone per area, smooth weights | Very low | **Main choice** |
| **Squash and stretch** | The bone gets longer and thinner, or shorter and wider, so volume looks constant | Bones with no children, or the scaling skews them | Almost free | **Yes, small** |
| **Look-at bones** | A bone aims at a moving point and stretches toward it | A stable "up" direction so it doesn't flip | Very low | Optional |
| **Pose helper bones** | Extra bones follow joint angles, to keep a bent hip round | More bones and careful weights | Very low | Only where a pose looks broken |
| **Corrective shapes** | A sculpted fix fades in at certain poses | Sculpts plus a script to drive them | [One extra GPU job per active shape](https://docs.unity.com/en-us/engine/current/script-reference/unityeditor/playersettings/meshdeformation) in Unity's plain GPU mode | A few at most |
| **Painted shader mask** | The graphics chip shifts painted soft areas by a spring value | Painted mesh, shader changes | Low, but paid in every drawing pass | Option 3 |
| **Cloth or soft body** | Many linked points are simulated and drag the visible mesh along | A second mesh, collision, much tuning | High. [Magica's guide](https://magicasoft.jp/en/mc2_performance/) rates mesh cloth 4 stars of load against 1 for bone cloth | No |
| **Baked motion** | Sway is stored in the animation clip | Finished clips | Almost free | Yes, for victory poses |
| **Motion stored in textures** | Every point's position is saved per frame | A lot of memory; can't react to play | Memory heavy | No |

Two more were checked. [Velocity skinning](https://arxiv.org/pdf/2104.04934) bends soft areas using movement speed alone. It took about twice the time of normal skinning on the authors' laptop. It also stops the moment the body stops, so there is no settle. Machine-learned muscle, as in [Spider-Man: Miles Morales](https://www.playstationlifestyle.net/2021/03/31/miles-morales-ps5-muscle-deformation/), is far beyond our needs.

## Your fat layer idea

Film characters are often built in layers: skeleton, muscle, fat, skin. In [Houdini](https://www.sidefx.com/docs/houdini/muscles/overview.html), the distance between the skin and what lies beneath sets how thick the soft tissue is.

The best model for us is Disney's *Zootopia*. [Its artists copied the body surface and pushed the copy inward](https://media.disneyanimation.com/uploads/production/publication_asset/134/asset/flesh_final_2016_04_22_10_00.pdf). Where the gap was wide the body moved more, and where it was thin the body followed the skeleton. The goal was stylised appeal, not realism.

**Should we run a second mesh on the phone? No.** Players would never see it, it adds drawing work, and it could poke through the skin. At 8,000 to 14,000 triangles, a few well-weighted bones should look nearly the same.

**Should we use it in Blender? Yes:**

1. Copy the body and shrink it inward: a lot at thighs, hips, belly, calves and upper arms, and almost nothing at knees, elbows, shins, hands and ribs.
2. Measure the gap at every point. That becomes a "softness map".
3. Use the map to place the new bones and set how strongly each one pulls the skin.

This gives you one layer to sculpt when an area should be softer or firmer. EA's free [Dem Bones](https://github.com/electronicarts/dem-bones) can turn a full simulation into bones automatically. With this few bones, doing it by hand is simpler.

## Free tools or our own script?

| Tool | Licence | Verdict |
|---|---|---|
| **Our `SpringBones.cs`** | Ours | **Extend it.** It already has fixed steps, swing limits, collision spheres and a reset. |
| [JigglePhysics](https://github.com/naelstrof/JigglePhysics) | MIT, free | Best backup. It has stretch, limits and collision, and smooths between steps. It never changes bone scale, so there is no true squash. [Pause and teleport glitches](https://github.com/naelstrof/JigglePhysics/issues/67) are still open. |
| [UniVRM SpringBone](https://github.com/vrm-c/UniVRM) | MIT, free | Well maintained, but [bone length is fixed](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_springBone-1.0/README.md), so it swings like ours does now. No gain. |
| [Unity-chan SpringBone](https://github.com/unity3d-jp/UnityChanSpringBone) | MIT, free | Main code last changed in 2021. Swing only. |
| [EZSoftBone](https://github.com/EZhex1991/EZSoftBone) | MIT, free | Works along similar lines to ours, with no clear gain. |
| Unity [Cloth](https://docs.unity.com/en-us/engine/6000.6/manual/physics-section/physics-overview/class-cloth) and [Damped Transform](https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.4/manual/constraints/DampedTransform.html) | Come with Unity | Cloth is for clothing. Damped Transform lists no limits or collision. |
| [Magica Cloth 2](https://assetstore.unity.com/packages/tools/physics/magica-cloth-2-242307) | **Paid**, $35 list | Strong, with a mode for this job. I found no free version of the simulator. |
| [Dynamic Bone](https://assetstore.unity.com/packages/tools/animation/dynamic-bone-16743) | **Paid**, $20 | No need. |
| VRChat PhysBones | [Not allowed outside VRChat](https://hello.vrchat.com/legal/sdk) | Can't be used. |

None of these were installed or tested on our Unity version. Extending our script is the better choice: the missing parts are small, it already fits our slow motion, and we depend on nobody else's updates.

## What it takes on our characters

### Bones

| Character | New bones | Total |
|---|---|---|
| Player | 9: two each for hips, thighs, calves and upper arms, plus one for the belly | 69 |
| Boss 1 | 2: upper arms only | 66 |

- The boss sits in her ring up to the chest and her model has no lower legs, so other bones would be hidden. Future standing bosses would need the full set.
- The two chest bones stay and switch from swinging to sliding.
- **The player would pass the art bible's 60-bone limit, so that needs your OK.** Gakuen Idolmaster uses 321 and Uma Musume about 160. VRChat's [mobile guide](https://creators.vrchat.com/avatars/avatar-performance-ranking-system/) rates up to 90 as "Good", along with 16 moving bones and 4 collision shapes. We would have 15 moving bones on the player.

### Weight painting

- Paint once on the preview body (`PlayerBlockout_Fused`). Our script already copies weights from it to the game body and the clothes, so skin and swimwear move together.
- Each new bone fades out smoothly and never fully controls a point: about 60 to 80% at its centre.
- The script keeps only the 4 strongest bones per point, so check that the new bones survive at the hips and shoulders.
- Each soft bone needs to be an end bone with nothing attached below it, so it can squash without bending the limb.

### Keeping it cute and Teen 12+

- **No area stands out.** If your eye goes to one place first, turn that place down. The chest should never move more than the thighs or arms.
- **Small limits.** Start at 5 to 10 mm on a life-size body.
- **Quick settle.** Aim for one or two soft bounces, then stop. Studies of runners' legs found that real tissue also [dies down within one or two cycles](https://static1.squarespace.com/static/5c3fa137e2ccd104c581bbf8/t/5c3fee047ba7fc1e4300ada3/1547693572944/Wakeling+et+al.+Muscle+activity+damps+%282002%29.pdf).
- **Always a cause.** Move on dashes, stops, hits and bombs, never by itself in menus or idle poses.
- **Let it travel.** Start near the impact and reach the next area a few hundredths of a second later. Give left and right slightly different speeds.
- **Keep firm parts firm.** Still knees, shins and elbows make her look athletic.

The ESRB's [Teen category](https://www.esrb.org/ratings-guide/) allows "suggestive themes", but the final rating comes from the store questionnaire. I found no official rule about jiggle.

### What you will see in play

During normal play, 1 cm of movement is only about 1 to 2 pixels on the player and 2 to 3 on the boss. I estimated that from the browser version's character sizes on a 1080-pixel-wide screen. So hair, body lean and animation carry the gameplay view, and soft bones mostly pay off in replays. Use separate strength settings for the two.

**The planned character animations matter as much as this work.** Soft areas need a moving body to react to, and today both characters hold a pose.

## Steps for each option

### Option 2, also stage 1 of option 1: tune-up

**Code session**
1. Smooth the springs between steps, so they move on every frame in slow motion.
2. Raise the Mobile skin setting from 2 to 4 bones per point and compare frame rate on the phone.
3. Add a `Kick(direction, strength)` call, and fire it on hits, bombs, hard stops and boss damage.
4. Check a replay on the phone.

**Art session:** nothing.

### Option 1: soft bones across the body (recommended)

**Art session, after stage 1**
1. Build the inner fat layer and softness map in `player.blend`.
2. Add the 9 player bones, paint them from the map, and copy the weights to the game body and clothes.
3. Render test poses with each bone pushed to its limit. Check for creases, and for skin showing through clothes.
4. Re-export the player, then add the boss's 2 arm bones.

**Code session**
1. Add a slide mode to `SpringBones.cs`: position offset, a tighter limit inward than sideways, and slight squash. Scale it to the character's size, because the boss is about 10 times larger.
2. Give each area its own settings, plus a gameplay strength and a replay strength.
3. Delay kicks slightly with distance from the impact.
4. Add an off switch for posed moments, and keep the reset after teleports.
5. Measure on the phone with springs off, then on.

Starting values, which are my guesses to tune by eye:

| Area | Bounces per second | Largest shift |
|---|---|---|
| Calves | 7 | 5 mm |
| Thighs | 5.5 | 10 mm |
| Hips | 5 | 8 mm |
| Belly | 4.5 | 6 mm |
| Upper arms | 6.5 | 6 mm |
| Chest | 5.5 | 6 mm, less than today |

### Option 3: soft skin layer in the shader

**Art session:** everything in option 1, then store the softness map in the mesh's vertex colours and export again.

**Code session**
1. Send the spring values to `Toon.shader` and shift the soft areas there.
2. Make the same change in all five shader passes, or outlines and shadows will drift away from the body.
3. Correct the shading where the surface moves, then measure on the phone.

The gain is a smoother falloff than bones give. The catch is a more complex shader for an effect seen mainly in close-ups.

## What is still uncertain

- **Phone cost.** The best spring-bone figure I found is a 2018 Unity Japan slide suggesting [6 characters with 100 spring bones each at 30 fps on an iPad mini 2](https://www.slideshare.net/UnityTechnologiesJapan002/unite-tokyo-2018vtuber) was within reach. It is encouraging, but it isn't a benchmark.
- **The steppy slow motion** comes from reading the code and settings. I haven't watched it on your phone.
- **Real tissue data** covers legs only. I found no measurements for the belly, arms, hips or chest.
- **Japanese sources** were read through machine extraction. I rechecked the main claims for Gakuen Idolmaster, Tekken 8, Guilty Gear, Uma Musume's bone counts and the first Soft Engine interview. The others were read once.

## What I need from you

1. Which option: 1 (recommended), 2 or 3?
2. If 1 or 3: is about 70 bones OK for the player, up from 60?
