# Anime-style dramatic staging and camera work for power poses and hero moments (Blender previs and Unity mobile)

Scope note: this covers techniques only. Named works (JoJo's Bizarre Adventure, Guilty Gear Xrd, Street Fighter, Dragon Ball FighterZ, Touhou, Peggle, Genshin/Honkai) appear only for analysis. Our game uses original characters and must copy principles, never specific poses, iconography or katakana treatments. Where a number has no primary source it is marked as a heuristic in Inferences, not as a cited fact.

## 1. What visual techniques define the dramatic anime power pose, as reproducible steps?

### Takeaway
The "menacing" power pose combines a classical or fashion-derived contrapposto body (weight on one leg, shoulders and hips counter-rotated, head turned), an exaggerated camera (low, wide, often rolled), and 2D overlays (radial or speed lines, impact frames, a held freeze, floating onomatopoeia). The most reliable sources describe what these devices are and mean. Frame-exact timings mostly come from fan or SEO pages and should be treated as starting points.

### Cited Findings
- JoJo's poses draw on fashion photography: Araki often uses women's fashion magazines for pose reference, even for male characters. He names Gianni Versace and Christian Dior among his heroes, and also cites fashion photography, kabuki and Western art, especially Rodin. — [JoJo Wiki: JoJo Poses](https://jojowiki.com/JoJo_Poses); [JoJo Wiki: cultural influences](https://jojowiki.com/List_of_cultural_influences_of_JoJo%27s_Bizarre_Adventure)
- Commentators link the stances to Greek and Roman statuary and contrapposto, and report a claim that one protagonist was meant to look like Michelangelo's David. (These are secondary or fan sources.) — [Game Rant](https://gamerant.com/jojo-araki-art-style-change/); [Medium essay](https://medium.com/@awyongkx/hirohiko-araki-9b154df0f149)
- The "menacing" device is katakana onomatopoeia (ゴゴゴ / ドドド) floating around a posing character to show tension, sometimes with the camera circling the pose. — [JoJo Wiki: JoJo Poses](https://jojowiki.com/JoJo_Poses)
- Speed lines (スピード線) are drawn on the background to show velocity. Radial lines from a central point to the panel corners show strong impact or force. Speed-line-like lines are also drawn when nothing is moving, to show force, excitement or tension. — [Japanese with Anime: motion lines](https://www.japanesewithanime.com/2020/03/motion-lines.html?m=1)
- Impact frames are brief, highly stylised frames (often high-contrast or inverted colour) that mark the moment of contact "for a split second". They became a widely shared online meme around 2023 after their use in One Piece. — [Know Your Meme: Impact Frames](https://knowyourmeme.com/memes/cultures/impact-frames)
- A smear frame distorts the subject over 1 to 2 frames between key poses to show the path of motion. An impact frame focuses on the moment of collision instead. — [Wikipedia: Smear frame](https://www.wikipedia.org/wiki/Smear_frame); [Know Your Meme](https://knowyourmeme.com/memes/cultures/impact-frames)
- In 3D film, smears were made with squash and stretch plus overlaid 2D effects, and Spider-Verse animated mainly "on twos" (each pose held for 2 frames at 24 fps, so 12 poses per second), switching between ones and twos per character and situation. — [CG Spectrum](https://www.cgspectrum.com/blog/spider-man-into-the-spider-verse-how-they-got-that-mind-blowing-look); [Creative Bloq](https://creativebloq.com/features/how-into-the-spider-verse-got-its-mind-blowing-look)
- Hitstop (hit freeze): the animation pauses for a few frames when an attack lands to stress its power, sometimes with screen shake. Sakurai treats it as a visual effect distinct from hitstun. — [Source Gaming: Sakurai column 490](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/)
- One analysis puts typical hitstop at roughly 9 / 11 / 13 frames (60 fps) for light / medium / heavy hits, scaling with attack strength. This is a community source, and values vary by game. — [critpoints.net](https://critpoints.net/2017/05/17/hitstophitfreezehitlaghitpausehitshit/); [SmashWiki: Hitlag](https://www.ssbwiki.com/Hitlag)

### Inferences
These are reproducible recipes built from the findings above. The numbers are heuristics unless cited.
- **Contrapposto power pose (Blender rig):** put 100% weight on one leg with that hip raised. Rotate the pelvis about 10 to 20° one way and the ribcage about 20 to 40° the other (counter-twist). Tilt the shoulder line against the hip line. Turn the head toward the camera with the chin slightly down so the eyes read. Keep one hand near the face or in a strong gesture, which gives the camera a second focal point next to the face. Push every angle past "natural" because the camera flattens depth. Check the silhouette in solid black first: the pose must read as a distinct shape.
- **Menacing overlay (original version):** design our own glyph or symbol set rather than reusing ゴゴゴ. Spawn 3 to 6 glyphs on a screen-space canvas around the character (not on the face). Give them a slow drift of about 5 to 15 px/s plus a small scale pulse, and fade them in over about 6 frames. This keeps the "tension" principle without copying iconography.
- **Impact frame:** for 2 to 4 frames, swap to a flat palette (black, white and one accent colour) or invert the colour grade, add radial lines centred on the contact point, then snap back. In Unity this can be a URP full-screen pass or a quick Volume weight toggle. In Blender previs, keyframe a material or compositor mix to 1 for 2 to 3 frames.
- **Freeze-frame hold:** freeze the pose for about 0.3 to 0.8 s at the peak while overlays and the camera keep moving (unscaled time). Movement in the overlays stops it reading as a stall.
- **Stepped 3D animation:** in Blender, use Constant interpolation, or a Stepped F-Curve modifier with a step size of 2, to fake "on twos" for anime timing. Mixing ones (fast action) with twos (poses) follows the Spider-Verse practice.

### Gaps
- No primary (studio or animator) source gave exact frame lengths for impact frames or freeze holds in TV anime. The "1 to 3 frames" figures found online came from SEO pages and were excluded.
- I found no primary source on how Araki or the David Production anime staff decide camera angles for poses. Only fan analysis was found.

## 2. Camera: focal lengths, heights, Dutch angles, framing, push-ins, timing, and how to do it in Blender and Cinemachine

### Takeaway
A "hero" read comes from a camera below eye line, angled up, often on a wide lens close to the subject (more distortion and a bigger-looking subject), optionally rolled 15 to 25° (up to 45°). Cinemachine exposes this directly through Lens Field of View, Dutch (roll in degrees), Impulse for shake, and Timeline. Slow motion needs Brain, Impulse and Timeline set to unscaled time so the camera keeps moving while gameplay slows.

### Cited Findings
- The low-angle shot is the "hero shot". The camera sits below eye line pointing up. Positions range from just under eye line to ground level, with the standard version at roughly waist-to-chest height. — [MasterClass](https://www.masterclass.com/articles/low-angle-shot-explained); [Adobe: low-angle shot](https://www.adobe.com/creativecloud/video/hub/ideas/what-is-a-low-angle-shot); [Soundstripe](https://www.soundstripe.com/blogs/low-angle-shot)
- A wider lens is advised for low-angle shots so the subject seems bigger. Distortion increases with a wide lens close to the subject. Adobe gives 16 to 35 mm as a typical wide range. — [PremiumBeat](https://www.premiumbeat.com/blog/how-to-frame-a-low-angle-shot-like-a-master-cinematographer); [Adobe: shot types](https://www.adobe.com/vn_en/creativecloud/video/discover/types-of-shots-in-films.html)
- A Dutch angle is a roll off the horizontal, typically 15 to 45°, with 15 to 25° suggested for a noticeable tilt. A tilt of only a few degrees can look like a mistake. — [Adobe: Dutch angle](https://www.adobe.com/creativecloud/video/production/cinematography/camera-shots-and-angles/dutch-angle-shot)
- Cinemachine: `LensSettings.Dutch` is the camera's roll on the z-axis in degrees, a property unique to the CinemachineCamera. Field of View can be vertical or horizontal depending on the Camera setting. A 50 mm lens on a Super 35 sensor equals a Field of View of 19.6°. — [Cinemachine 3.1 LensSettings](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/api/Unity.Cinemachine.LensSettings.html); [CinemachineCamera manual](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineCamera.html)
- The Cinemachine Recomposer extension adds Dutch (roll) and Tilt adjustments on top of a procedural camera, which is useful for adding a dramatic roll to an existing follow cam. — [Cinemachine Recomposer](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/api/Unity.Cinemachine.CinemachineRecomposer.html)
- Impulse Listener: Gain 1 = normal, 0 = muted. Cinemachine 3.1 added Signal Combination Mode. — [ImpulseListener API](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.0/api/Unity.Cinemachine.CinemachineImpulseListener.html); [3.1 changelog](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/changelog/CHANGELOG.html)
- Slow motion: CinemachineBrain.IgnoreTimeScale makes cameras respond in real time "even if the game is running in slow motion". Impulse has its own ignore-time-scale setting, otherwise shake decay slows with time scale. A Timeline Playable Director can use the Unscaled Time update method. One developer reported a DSP-time Timeline running too fast on Android. — [Brain.IgnoreTimeScale](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.0/api/Unity.Cinemachine.CinemachineBrain.IgnoreTimeScale.html); [Unity forum: impulse unscaled decay](https://forum.unity.com/threads/impulses-unscaled-decay-time.734813/); [Unity discussions: slow motion via Timeline](https://discussions.unity.com/t/how-to-achieve-slow-motion-by-timeline/724700); [Unity discussions](https://discussions.unity.com/t/use-unscaled-gametime-for-camera-blends/764831)
- A known bug report: `CinemachineImpulseSource.GenerateImpulseAt` keeps moving the camera when timeScale = 0, which matters for full freeze frames. — [Unity Issue Tracker](https://issuetracker.unity3d.com/issues/cinemachineimpulsesource-dot-generateimpulseat-continues-to-move-the-camera-when-timescale-is-set-to-0)

### Inferences
These are practical numbers (heuristics, from cinematography convention and not from the sources above unless stated).
- **Lens map (35 mm full-frame equivalent; Blender defaults to a 36 mm sensor width):**
  - 18 to 24 mm: power-pose "hero" shot. Camera at knee to hip height, 1.5 to 3 m from the character, looking up 10 to 25°. Hands and feet nearest the lens grow. Put the near hand or weapon toward camera, never the torso or hips.
  - 35 mm: full shot (head to toe) for victory poses. It is the safest default for a Teen rating because it shows the whole figure at neutral scale.
  - 50 mm: cowboy or medium shot (mid-thigh or waist up) for boss intros and name cards.
  - 85 to 135 mm: extreme close-up on the eyes only (a horizontal band from brow to the bridge of the nose) for the "lock-on" beat. A long lens flattens the face and keeps it flattering.
  - In Cinemachine, set Lens to Physical, or convert FOV from focal length: vertical FOV = 2·atan(sensorHeight / (2·f)). The documented 50 mm on Super 35 → 19.6° confirms the relation.
- **Dutch:** use 15 to 25° for "menace" or villain beats. Keep hero victory shots level or at 5 to 10° at most, so the tilt reads as intentional rather than a mistake. Animate the Dutch from 0 to the target over 6 to 10 frames on the push-in.
- **Shot sequence for a 2 to 3 s hero beat at 30 fps (mobile):** frames 0 to 4 are a hitstop freeze plus impact frame; frames 4 to 20 are a fast push-in (FOV narrows 10 to 15° with an ease-out); frames 20 to 60 hold the pose with slow drift (orbit 3 to 8°) and overlays animating; frames 60 to 75 cut or blend back to gameplay. Use Cinemachine priority switches with a Cut or 0.2 to 0.4 s EaseInOut blend.
- **Whip pan:** a 4 to 6 frame blend between two cameras with radial or motion lines in screen space to hide the in-between. On mobile, avoid real motion blur and use overlay streaks instead.
- **Blender previs:** use one camera object per shot. Bind them to timeline markers (Ctrl+B "Bind Camera to Markers") to cut between shots. Keyframe the focal length for push-ins and Z-rotation (roll) for Dutch. Use Track To or Damped Track on an Empty at the face so the face stays framed. Match the Blender sensor size to the Unity Physical camera sensor so the mm values carry over.

### Gaps
- The Blender manual camera page returned 403, so Blender defaults (50 mm focal, 36 mm sensor) and the marker-binding workflow are from working knowledge. Verify them against docs.blender.org.
- I found no published per-shot camera data (mm, height) from anime productions or from shipped game hero cameras.

## 3. How shipped games stage hero moments: victory poses, boss intros, title cards, slow-motion kill cams

### Takeaway
Games use a small set of conventions: freeze, flash and zoom on activation (fighting-game supers), a portrait cut-in, a WARNING or name banner for boss entrances, and slow motion plus zoom on the decisive final moment (Peggle's Extreme Fever is the closest analogue to a bounce game). Players complain when cinematics run long, so keep them short or skippable.

### Cited Findings
- Street Fighter III introduced the zoom-in, screen freeze and flashing lights on super activation. Street Fighter IV used full-motion zoom-ins for Ultra moves. Marvel vs. Capcom-style games flash a character portrait, and some show a "defeated" portrait when a super scores the KO. — [TV Tropes: Super Move Portrait Attack](https://tvtropes.org:443/pmwiki/pmwiki.php/Main/SuperMovePortraitAttack)
- Cinematic super lengths measured: about 1.5 s (Chun-Li's Senretsukyaku) to 3.8 s (Ryu's Ryuko Ranbu). Many players wanted the match timer frozen during super cinematics. — [GamesBeat](https://gamesbeat.com/you-can-make-a-snack-before-these-fighting-game-supermoves-finish/)
- Dragon Ball FighterZ was reported to do "weird stuff behind the camera" during cinematics (off-camera cheating of models and scenes for the shot). Only the headline was seen, not the article body. — [Kotaku](https://kotaku.com/dragon-ball-fighterz-does-some-weird-stuff-behind-the-c-1822698404)
- Implementation pitfall: a cutscene camera anchored to the player broke when characters were far apart or airborne. The fix was to spawn the cutscene as a prefab and freeze the gameplay camera. — [UFE forum](https://ufe3d.com/forum/viewtopic.php?pid=9453)
- Shmup and danmaku boss entrances commonly use a boss warning siren with on-screen text naming the boss. Examples include a red-on-black WARNING with an alarm while the boss health bar fills, and a pre-boss screen giving the player about 2 s to prepare. — [TV Tropes: Boss Warning Siren](https://tvtropes.org/pmwiki/pmwiki.php/Main/BossWarningSiren)
- Boss title cards (name plus epithet splash) are a cross-genre convention, for example Enter the Gungeon. — [TV Tropes: Boss Banner](https://tvtropes.org/pmwiki/pmwiki.php/Main/BossBanner)
- Peggle's Extreme Fever: as the ball nears the last orange peg the camera zooms in, the game goes into slow motion, a drum roll builds and Ode to Joy plays. It started as a placeholder text plus music, and the zoom was added later. The rationale was that the team could not distract players during aiming, so the end-of-level moment was where the flourish belonged. PopCap patented zooming on the ball plus a slow-motion mode. — [Wikipedia: Peggle](https://wikipedia.com/wiki/Peggle); [Gamezebo](https://www.gamezebo.com/news/peggle-how-a-spark-started-a-fever/); [Justia patent 8398476](https://patents.justia.com/patent/8398476)
- In Peggle, the zoom and the slowdown are separate systems: with 3D acceleration off the zoom disappears but the slowdown remains. — [speedrun.com thread](https://www.speedrun.com/post/jxse6)

### Inferences
- **Classy rather than gratuitous:** cinematics take control only at natural breaks (stage clear, boss entry, final hit), never during aiming or dodging (the Peggle rationale). Keep them at 1.5 to 3 s (the fighting-game range). Make repeats skippable or shorter after the first viewing. Pause gameplay timers during them.
- **Patent caution:** PopCap's patent covers a zoom-plus-slow-motion on a final peg. Our game is a bounce/shmup hybrid, so get legal advice before copying the exact "zoom on ball approaching last target plus slow motion" mechanic. The general idea of a slow-motion finisher is widespread, but the specific claim exists.
- **Boss intro recipe (original):** about 0.5 s of red or black WARNING stripes with an alarm, then a 50 mm medium shot of the boss with a slow push-in and a low angle with a 15° Dutch, then a name card (name plus epithet in our own typography) sliding in over 8 to 12 frames, held 1 s, while the health bar fills. Hand back to gameplay with a 0.3 s blend. Total about 2.5 to 3 s.
- **Victory pose recipe:** 35 mm full shot with the camera at chest height or slightly lower, a level horizon or ≤10° Dutch, and a 3 to 8° slow orbit. The character holds the pose on twos with a rim light flare and a radial-line burst behind (not in front of) the character. Show the score UI after the pose lands.
- **Kill-cam or finisher slow motion:** drop Time.timeScale to 0.2 to 0.3 for 0.5 to 1.0 s and keep the camera, UI and overlays on unscaled time. Ramp back over about 0.2 s, because snapping back reads as a hitch.
- Model cheats per shot, as DBFZ and Xrd did by adjusting per camera, are a legitimate tool: scale a near hand down or rotate the head toward camera only in the cinematic camera.

### Gaps
- No GDC talk or developer write-up on victory-pose camera design was found. The fighting-game evidence is community or press level.
- The Touhou spell-card cut-in layout (portrait size, timing) was not documented in any source found.
- No sources on "kill cam" design (for example Sniper Elite) were retrieved within the search budget.

## 4. Toon-shading tricks for drama, and how real-time anime games handle poses per camera

### Takeaway
Arc System Works' Guilty Gear Xrd approach is the reference: keyframe-only "limited" animation, heavy bone rigs that allow 2D-style squash and stretch per shot, inverted-hull outlines with vertex-colour-painted thickness, and data stored in vertex attributes so close-ups hold up. miHoYo-style rendering adds multi-ramp shading, a constant-width rim light and SDF face shadows. Unity Toon Shader exposes rim light controls (colour, level, area, feather off for a hard edge, light-direction and inverted rims, mask).

### Cited Findings
- The GDC 2015 talk "GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D" was given by Junya C. Motomura of Arc System Works. — [GDC Vault](https://gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The); [Arc System Works](https://www.arcsystemworks.com/?p=812)
- Xrd: a freely movable 3D camera made dynamic camera direction possible. Because 2D-style exaggeration (stretch, squash, enlarge) is not possible in ordinary 3D, characters received 400 to 600 bones each. Animation used keyframes only, with cel-style timing rather than motion-interpolated 3D. — [Famitsu (Japanese)](https://www.famitsu.com/news/201503/08073525.html); [Game Watch (Japanese)](https://game.watch.impress.co.jp/docs/news/20150307_691725.html)
- Xrd stores shading and line data in vertex normals, vertex colours and UVs rather than textures, because "extra close-ups" expose texture resolution. — [Motomura talk transcript via Amara](https://amara.org/videos/bDmpkclvfB5I/en/3103527)
- ASW outlines use an inverted hull: a duplicate mesh, flipped and slightly enlarged along the normals, drawn darker. Thickness is controlled by a hand-painted vertex-colour mask. Inner lines need separate techniques. — [ASW Academy: Guilty Gear Toon Line Control Techniques](https://docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng); [Polycount](https://polycount.com/discussion/comment/2344470); [Unreal forum: Xrd shader playground](https://forums.unrealengine.com/t/guilty-gear-xrd-shader-playground/74763)
- Honkai Impact 3rd (miHoYo, Unite Tokyo 2018) covers multi-ramp character shading, main light, IBL, rim light and PCSS soft shadows. — [Unite Tokyo 2018 slides](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd)
- Community Genshin-style shaders use an SDF face-shadow texture encoding shadow coverage for light angles from 0 to 180° on the XZ plane, a script supplying the head's forward and left vectors, a sharp constant-width rim light, and a 2D hair shadow on the face, because shadow maps give poor face shadows. — [URPSimpleGenshinShaders](https://github.com/NoiRC256/URPSimpleGenshinShaders); [HoyoToon wiki](https://github.com/Melioli/HoyoToon/wiki/Using-the-Genshin-Shader)
- Unity Toon Shader rim light controls: Rim Light Color, Level, Adjust Rim Light Area (higher = narrower), Feather Off (hard edge), Light Direction rim, Inverted Light Direction rim, and Rim Light Mask with Mask Level from -1 to 1. — [Unity Toon Shader: Rim Light](https://docs.unity3d.com/Packages/com.unity.toonshader@0.15/manual/Rimlight.html)

### Inferences
- **Drama lighting for a pose:** in cinematic cameras only, switch to a stronger, harder back or side rim (Feather Off, narrow area, warm or accent colour) and push the shadow ramp to 2 hard steps. Gameplay keeps a softer setup. This is cheap on mobile because it is a material parameter swap via MaterialPropertyBlock or a Timeline-driven Volume.
- **Face shadows:** use an SDF or hand-authored face shadow (or simply flat-lit faces) so the face never gets ugly shadow-map blotches in close-ups. This matters because the brief requires face-forward shots.
- **Outline thickness for drama:** scale the outline width with camera distance or FOV so lines stay a constant screen width in wide-angle close shots. Optionally thicken outlines by 1.5 to 2 times during the freeze-frame beat for a "manga panel" read. Paint vertex-colour masks to thin lines at fingers and hair tips (ASW practice).
- **Per-camera pose cheats (Xrd style):** add a "cine" bone layer, with scale bones on hands and head, so the cinematic camera's wide lens does not balloon near limbs. Apply it only during cinematic shots.
- **Mobile budget:** prefer screen-space overlays (speed-line sprite sheets, a radial-line quad, an impact-flash full-screen colour) over particle-heavy or post-process-heavy effects. Use colour inversion through a single URP Volume or LUT swap for 2 to 4 frames.

### Gaps
- The Motomura PDF handout (ggxrd.com) failed to load (connection refused), so Xrd-specific camera FOV values and the per-frame model adjustment method could not be confirmed from the primary document.
- The Unite Tokyo 2018 slide contents (exact ramp and rim parameters) were only seen as a summary.
- miHoYo has no confirmed official source on how its SDF face maps are authored.

## 5. Teen-rating-safe framing: ESRB, PEGI and IARC guidance, and keeping slow motion dramatic without lingering on bodies

### Takeaway
Rating boards define content categories (innuendo, suggestive or sexual themes, nudity), not camera rules. Leering camera work, however, is exactly what turns ordinary content into "sexual posturing" or "suggestive" material. Under IARC (Google Play and other storefronts), PEGI 12 is the band where sexual innuendo or posturing begins to attract a descriptor, so the safe policy is framing rules that make suggestive readings impossible.

### Cited Findings
- ESRB Teen: content generally suitable for ages 13 and up, and may contain violence, suggestive themes, crude humour, minimal blood and similar content. Suggestive Themes are "Mild provocative references or materials". Sexual Themes are "References to sex or sexuality". Partial Nudity is "Brief and/or mild depictions of nudity". Fantasy Violence covers violent actions of a fantasy nature, easily distinguishable from real life. — [ESRB Ratings Guide](https://www.esrb.org/ratings-guide/)
- PEGI: a PEGI 12 game can carry a sexual content descriptor for sexual posturing or innuendo. PEGI 16 covers erotic or sexual nudity, and PEGI 18 covers explicit sexual activity. — [PEGI: What do the labels mean](https://www.pegi.info/what-do-the-labels-mean); [PEGI annual report 2015](https://www.videogameseurope.eu/wp-content/uploads/2017/06/pegi_annual_report_2015.pdf)
- IARC: the developer fills in one questionnaire and gets ratings for all participating regions, and Google Play uses IARC ratings. — [Google Play content ratings](https://support.google.com/googleplay/answer/6209544?hl=en)
- No rating-board source found addresses camera framing or shot composition directly. — (search result, see Gaps)

### Inferences
These are framing rules to adopt as house style, derived from the rating definitions.
- **Rule 1, the face is always the subject:** every cinematic shot's framing target (the Cinemachine LookAt or Track To Empty) is the head, or a point between head and chest for full shots. No shot targets the hips, chest or legs.
- **Rule 2, approved shot sizes only:** extreme close-up on the eyes (brow to nose band), close-up (head and shoulders), medium or cowboy (waist or mid-thigh up, face in the upper third), and full shot (whole body, head visible). No inserts or close-ups on any body part except hands and weapons in action.
- **Rule 3, low angles stay at distance:** wide-angle low shots (18 to 24 mm) are used at full-shot distance with the face in frame. The camera never passes under or behind a character at close range, and costume design should not depend on camera height.
- **Rule 4, slow motion moves through and does not linger:** slow-motion beats are tied to an action (hit, pose landing, final bounce) and end within about 1 s. Camera drift during slow motion orbits around the face height rather than tracking down the body.
- **Rule 5, pose language:** power poses express strength, confidence and menace (open chest, set jaw, gesture toward camera or opponent), not seduction. Avoid hip-thrust or arched-back "pin-up" variants, and apply the same rules to all genders.
- **Rule 6, review gate:** scrub every cinematic at 0.25× in Blender previs and in Unity, and check that the face is visible and the subject in every frame. Answer the IARC questionnaire honestly about any innuendo.
- These rules also align with the brief's "classy, not gratuitous" goal: hero moments feel earned when the camera is about the character's expression and action.

### Gaps
- ESRB, PEGI and IARC publish no camera or framing guidelines that I could find. The link between framing and "posturing" is my inference from the definitions.
- I did not retrieve the IARC questionnaire text itself, which may phrase sexual-content questions in ways relevant to camera work.
- I did not find platform-holder (Apple App Store, Google Play) policy text on suggestive framing within the search budget.
