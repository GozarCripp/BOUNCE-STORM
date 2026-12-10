# Theory of strong, dramatic, classy character poses (for posing a 3D humanoid in Blender)

Note on sourcing: several high-value pages could not be fetched. Animation Mentor's blog returned 403, the UW CSE posing PDF needs a login, the Bournemouth (Fonseca) poster was bot-blocked, and the Peachpit and Animator Island pages failed. Where a finding comes only from a search-result snippet and not a fetched page, it is marked "(snippet)". The classic books (Williams, Stanchfield, Hampton) were not opened directly; see Gaps.

## 1. Line of action, C and S curves, gesture, and how to set them up in a rig

### Takeaway
Set one clear C or S curve through the whole body first, before touching limbs. Build it from the support foot through the hips, spine and neck to the head or the leading hand. A straight vertical line reads as a statue. Push the curve further than feels realistic, then fit the limbs to it.

### Cited Findings
- Start with one fluid stroke through the whole body. A straight vertical line looks "statue-esque". Aim for a C or S curve: the stronger the curve, the more dynamic the pose — [PoseMyArt: dynamic poses guide](https://posemy.art/blog/how-to-draw-dynamic-poses-guide/)
- Workflow: place torso, head and hips first, then set one clear curve or angle through the body. In a reach, the line runs from the supporting foot through the torso to the reaching hand — [Cursa: Readable Poses, Silhouettes and Line of Action](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Priority order: story point, then clarity (silhouette and line of action), then anatomy, then details. Work big to small: gesture block, limb statement, silhouette polish, anatomy cleanup, detail pass. Keep hands and feet simple until the pose reads — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- "If the pose can't be described in one sentence, the story point isn't dominant enough" — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Keep one dominant gesture and avoid competing directions in elbows, wrists, knees and fingers — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Check the arms, hands and feet against the main line, not just the torso. A small change to one thumb or foot can strengthen the whole line (lynda.com "Creating strong lines of action", snippet) — [LinkedIn Learning / lynda](https://www.lynda.com/Animation-tutorials/Creating-strong-lines-action-poses/134617/159430-4.html)
- A clean line of action makes the character's intent readable at a glance (Brendan Kirschbaum, snippet) — [AnimSchool blog: pose appeal](https://blog.animschool.edu/tag/pose-appeal/)
- Spine: give it a slight curve, combining rotation, bend and side-to-side for organic flow. Avoid rigid straight spines unless you want a mannequin look. Rotate the major joints (hips, shoulders) first, then refine elbows, knees, wrists and ankles — [Poser: From Stiff to Stylish](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- Relaxed shapes use curves, S-curves, dropped shoulders and open hands. Tense shapes use straighter segments, raised shoulders, clenched hands and sharper corners. Commit to one dominant shape, then add one contrasting element — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Research tooling exists to fit a 3D character to a drawn line of action (Guay et al., SIGGRAPH 2013, "The line of action: an intuitive interface for expressive character posing", snippet) — [SIGGRAPH history archive](https://history.siggraph.org/?p=208370)

### Inferences
- In Blender: set the line on the root/torso/hips control and on each spine bone in turn (pelvis, then spine 1-3, neck, head). Spread the bend across all spine bones rather than bending one joint hard. That gives a smooth C or S instead of a kink. With IK legs, moving the hips keeps the feet planted, so build the curve from the hips without breaking foot contact (see section 9).
- A confident "hero" stance usually wants a gentle, readable C, chest slightly forward and up. An S suits elegant or relaxed. A near-straight vertical line is the right choice only for stiff, military or menacing stillness, and then deliberately.
- Quick check: draw the line on a viewport screenshot (Annotate tool, D+LMB). If you cannot draw one stroke from foot to head that the limbs follow, the pose lacks a line of action.

### Gaps
- No direct access to Richard Williams' or Stanchfield's exact wording on the line of action. Animation Mentor's posing articles were blocked (403).

## 2. Contrapposto and weight shift

### Takeaway
Put the weight on one leg. On that side the hip goes up and the shoulder comes down, so hips and shoulders tilt in opposite directions. The centre of gravity, roughly at the navel, must sit above the support foot. A line dropped from the pit of the neck should hit that foot, or land between the feet in a wide stance.

### Cited Findings
- The centre of gravity must sit over the base of support. It sits roughly at belly-button height and moves with the pose (snippet) — [Animator Island: Principles of Animation Physics Pt 4](https://www.animatorisland.com/principles-of-animation-physics-part-4/)
- When weight shifts, the hip rises and the shoulder drops on the weight-bearing side (snippet) — [Canvas Network course quiz: Weight Shift](https://learn.canvas.net/courses/962/quizzes/8773)
- The weight-supporting foot sits where the centre-of-gravity line, dropped from the neck, meets the ground (snippet) — [MediBang: about posing basics](https://medibangpaint.com/en/use/2020/10/about-posing-basic)
- If one support is closer to the centre of gravity, it carries proportionally more of the weight (snippet) — [Animator Island Pt 4](https://www.animatorisland.com/?p=3896)
- In action poses, don't keep shoulders and hips level and parallel. When one shoulder rises, the same-side hip usually drops, giving a compressed side and a stretched side — [PoseMyArt](https://posemy.art/blog/how-to-draw-dynamic-poses-guide/)
- Drop a vertical line from the head. It should land between the feet for a grounded pose. Hips and feet are often overlooked, which produces "weightless" poses — [Poser: From Stiff to Stylish](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- Make weight placement obvious by shifting the hips or shoulders or changing stance width — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Proko's "bean" (ribcage plus pelvis) models the squash, stretch and twist of the torso. The side where the forms compress gets the pinch and the opposite side gets the stretch — [Proko: How to Simplify the Motion of the Torso, The Bean](https://www.proko.com/the-bean/) (snippet)

### Inferences
- Rule of thumb for a standing hero pose: weight leg straight or nearly so, its hip raised a few degrees. The free leg is relaxed, knee slightly bent and forward, heel possibly lifted, and carries little weight. The shoulder line tilts the opposite way to the hip line. The torso pinches on the weight-leg side and stretches on the free side.
- Blender balance check: from the front and side orthographic views (numpad 1 and 3), check that a vertical through the pit of the neck and the navel lands on the support foot, or between the feet in a wide stance. If it falls outside the feet, the pose reads as falling, unless it is deliberately mid-action.
- Contrapposto turns a symmetrical "standing" into an attitude. It is the single most important fix for an idle or "T-pose with arms down" look.

### Gaps
- Exact degree ranges for hip and shoulder tilt in professional pose sheets were not found. Any numbers would be invented, so none are given.

## 3. Silhouette, negative space, tangents, twinning, asymmetry

### Takeaway
Judge every pose as a solid black shape at thumbnail size from the game camera. Open clear gaps of varied size between limbs and torso, so hands and feet separate from the body. Kill tangents, where edges almost touch: either overlap decisively or separate clearly. Break mirror symmetry (twinning) in every limb pair.

### Cited Findings
- Check the outer contour as a solid fill. Shrink the view: if the action reads at thumbnail size it will likely read in motion. Fix readability with spacing, not detail (move an elbow out, turn a wrist, shift the head, open the legs) — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Negative space: make gaps between limbs and torso intentional. Separate hands and feet from the body. Vary gap sizes (one large, one medium, one small) and avoid evenly sized gaps — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Tangents: don't let edges nearly touch. Common traps are hand against ribcage, elbow against waist, foot against the ground line, and jawline against the shoulder. Fix by moving the hand in front of or away from the torso, lifting or dropping the elbow, showing heel and toe separation, or tilting the head. A slight camera change can also fix a tangent — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- Pull limbs away from the torso, because limbs tight against the body disappear into the silhouette. Rotate the view to check for tangled or hidden limbs — [PoseMyArt](https://posemy.art/blog/how-to-draw-dynamic-poses-guide/)
- A pose that reads in silhouette and communicates the feeling will work in the full shaded version (snippet) — [Twins and Tangents blog: Silhouettes](https://twinsandtangents.blogspot.com/2012/04/class-1-week-5-silhouettes.html)
- Twinning is a mirrored, symmetrical pose lacking overlap and contrast. It is avoided because it ignores line of action, arcs, contrast and weight. Break it with a lean or angle change (snippet) — [Animator Island: Twinning 102](https://www.animatorisland.com/?p=2053)
- Add small imbalances: raise one shoulder, shift one hip, bend one knee more than the other. Avoid perfectly parallel feet; angle them slightly in or out — [Poser: From Stiff to Stylish](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- Check silhouettes under flat or backlit lighting — [Poser](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses). The Blender Character Animation Cookbook has a recipe for silhouette and mirrored rendering (snippet) — [Packt: Silhouette and mirrored rendering](https://packtpub.com/en-us/product/blender-25-character-animation-cookbook-9781849513203/chapter/blending-with-the-animation-workflow-6/section/silhouette-and-mirrored-rendering-ch06lvl1sec39)

### Inferences
- Blender silhouette setup: in Viewport Shading choose Lighting: Flat and Color: Single (black), with a white world or background. Or give the character a black emission material in a quick render. View it through the actual game camera at the size it will appear on screen (for a phone game, very small).
- Mirror check: flip the view horizontally (some workflows use a mirrored camera or flip the render output). A fresh-eye flip exposes lean and balance errors.
- Asymmetry rules for both arms or both legs: different heights, different bend amounts, different depths (one forward, one back), and different hand shapes. A symmetrical "both fists on hips" is the classic twinning trap; offset elbows and tilt the torso.

### Gaps
- The Animator Island twinning page timed out, so its full rule list was not verified beyond the search snippet.

## 4. Twist and torsion; foreshortening; posing for a specific camera

### Takeaway
Rotate the pelvis, ribcage and head on different axes and amounts, as in the "bean": a twisted, pinched and stretched torso looks alive. Always pose through the final camera. Turn limbs toward the camera to separate them, and accept foreshortening on limbs pointing at the lens.

### Cited Findings
- Twists: Proko uses S-curves and asymmetrical triangles to show the ribcage and pelvis facing different directions (snippet) — [Proko: The Bean](https://proko.com/course-lesson/how-to-simplify-the-motion-of-the-torso-the-bean)
- Combine rotation, bend and side-to-side in the spine for organic flow. Ease back extreme twist or bend that distorts the mesh — [Poser](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- A limb pointing at the camera should read compressed, as short overlapping forms, not full length. Use field of view to exaggerate curves and foreshortening — [PoseMyArt](https://posemy.art/blog/how-to-draw-dynamic-poses-guide/)
- Lock one camera angle and solve readability within it. Rotate limbs toward the camera to help separate them — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)
- In Blender rigs, the pelvis bone's pivot is often not at the ideal point for twisting, so a direct pelvis twist can look off (snippet) — [O'Reilly: Blender 2.5 Character Animation Cookbook, Rigging the pelvis](https://www.oreilly.com/library/view/blender-25-character/9781849513203/ch02s03.html)

### Inferences
- Practical torsion recipe: turn the pelvis about 3/4 to camera, counter-rotate the ribcage partly back toward camera, then turn the head a little further, or back the other way for attitude. Each block should differ in angle; never all three facing the same way.
- For "power", a slightly low camera (looking up at the character) makes the figure dominate. This is a common cinematography convention, but no fetched source in this research stated it, so treat it as unverified here.
- Pose in Blender from the active camera (numpad 0) with the final focal length. A pose built in an orthographic front view often falls apart in the game camera.

### Gaps
- No source fetched on specific camera heights or focal lengths for character select or hero screens. The low-angle power claim is unsourced here.

## 5. Hands and fingers

### Takeaway
Hands are never left at rig default. Rotate the fingers so they fan in an arc and overlap slightly, curl mainly at the first two joints, break the even spacing, and give the index and pinky distinct roles. Keep the wrist in line with the forearm unless the bend is deliberate. Pose hands last, but always pose them.

### Cited Findings
- From the default, rotate fingers slightly on Y for a natural arc across the palm, then on X to get natural overlaps (the pinky slightly covering the ring finger). A relaxed hand curves mainly at the first and second joints; save the last joint for tension (clench, grasp). In fists, keep the index slightly raised or angled and "avoid even spacing between knuckles" (Thom Roberts, AnimSchool) — [AnimSchool blog: hand posing](https://blog.animschool.edu/tag/hand-posing/)
- In stylized work, group fingers for a simpler, more dynamic silhouette and "reduce distracting negative space between fingers". Separating one finger or slightly bending the hand adds appeal. Don't overuse gestures (Brendan Kirschbaum on The Incredibles) — [AnimSchool blog: hand posing](https://blog.animschool.edu/tag/hand-posing/)
- Avoid "spatula hands" (flat, lifeless poses); use finger curls and wrist changes (snippet; page 403) — [Animation Mentor: How to animate hand gestures](https://www.animationmentor.com/blog/tutorial-how-to-animate-hand-gestures/)
- Relax the fingers into a gentle curl rather than leaving them flat or stiff; adjust hands last as polish — [Poser](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- Posing pitfalls include default rig poses and poor finger grouping and spacing (snippet) — [Agora: Anna hands posing pitfalls](https://agora.community/content/03-annahands-posing-pitfalls)

### Inferences
- Hand vocabulary for confident or classy poses (synthesised, not from a single source):
  - Fist on hip: knuckles or back of the wrist on the iliac crest, elbow pushed back and out to open negative space. Power.
  - Open hand on hip: fingers together and slightly curled, thumb back. Relaxed confidence.
  - Point: index straight, other fingers curled in a stepped cascade, thumb resting on the middle finger. Command.
  - Elegant open hand: fingers fanned, index and pinky slightly separated, middle and ring grouped, gentle curl at the knuckles. Grace.
  - Weapon or prop grip: all fingers wrapped at varied depths, index sometimes extended, wrist aligned with the line of action.
- Broken wrists: a sharp wrist bend with the hand at 90 degrees reads as limp or injured. Keep the back of the hand roughly continuing the forearm line, bending only slightly toward the action. A deliberately flexed wrist is a style choice; use it sparingly.

### Gaps
- No fetched source gave explicit wrist-angle limits or a canonical "power hands" sheet. Animation Mentor's hand article was blocked.

## 6. Head and neck tilt, chin angle, eye direction

### Takeaway
The head carries most of the attitude. Straight and level reads tough or neutral. Tilted reads softer or quizzical. Chin up with eyes down the nose reads confident or smug. Chin down with eyes up under the brow reads menacing or determined. The head tilt should either follow the body's line of action or oppose it on purpose.

### Cited Findings
- Tilt the head forward for shyness, back for confidence, sideways for curiosity. Match eye direction to the character's focus; avoid a neutral straight stare unless the scene needs it — [Poser](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- A straight head toughens a character while a tilt softens it; a tilt toward the lower shoulder adds confrontational energy (snippet; page not retrievable) — [Peachpit: Picture Perfect Posing, Three-Point Check Combinations](https://peachpit.com/articles/article.aspx?p=2185201)
- Head angle and tilt convey feeling; test emotional head positions in a mirror (snippet) — [Brian Lemay: Angles & Tilts](https://brianlemay.com/Drawingcourse/Anglesand%20Tilts.html)
- The head tilt should complement or contrast the gesture of the figure (Dan Gheno, snippet) — [Scribd: Drawing Faces](https://www.scribd.com/doc/209080440/Drawing-Faces)
- Tilting the head up shows more of the underside of the chin and less of the top of the head (snippet) — [Skillshare: Nina Rycroft](https://www.skillshare.com/en/classes/how-to-draw-the-head-from-every-angle-part-three/2102094469)
- Jawline against the shoulder is a tangent trap; fix it by tilting the head — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)

### Inferences
- Attitude cheat sheet (synthesised, verify by eye):
  - Defiant: chin slightly up and forward, head level or tilted toward the camera-side shoulder, eyes locked on camera.
  - Smug: chin up, head tilted a little to one side, eyes looking down the nose, one brow raised if the face rig allows.
  - Calm or regal: head level, neck long (shoulders down and back), small turn away from camera, eyes to camera.
  - Menacing: chin down, head forward of the shoulders, eyes up under the brow at the camera.
- In Blender, pose the neck and head as two steps: neck for the forward or back lean, head for the tilt and turn. Use an eye target bone so the gaze stays locked to the camera.
- Avoid the long-neck "turtle" (head too far forward) unless menacing, and avoid a hunched neck, which reads as insecure. Shoulders down and back lengthen the neck and read as poise.

### Gaps
- Peachpit's primary text was not retrievable, so the "tilt toward lower shoulder = confrontational" claim rests on a snippet.

## 7. Posing for attitude: confident and strong versus coy or sexualized (Teen 12+)

### Takeaway
Strength reads from grounded feet with stance at least shoulder-width, an open chest with level or squared shoulders, weight committed to the floor, and hands doing something purposeful: fists, hips, a weapon, a point, arms crossed. Coy or sexualized reads come from pigeon-toed or crossed knees, an exaggerated hip pop with a backwards arch, arms pressed inward to frame the chest, and a chin-down upward glance. Test each pose by asking whether it fits the character's personality; the Tracer case shows a pose that didn't was changed.

### Cited Findings
- Blizzard changed a Tracer victory pose after complaints that it did not fit her character. Rhianna Pratchett noted many, including the developers, felt the sexualized pose did not fit the character (snippet) — [Wikipedia: Gender representation in video games](https://www.wikipedia.com/wiki/Bikini_armor)
- A 2021 study (82 participants) found most participants found the non-sexualized versions of characters more appealing (snippet) — [Dechant, UCL Discovery](https://discovery.ucl.ac.uk/id/eprint/10194814/1/Dechant_Sexualization.pdf)
- A player critique described a common female pose with inward-bent arms as "frail" and as needlessly accentuating the chest (snippet) — [Medium: On Designing Better Women in Games](https://medium.com/@Ruby_Magatama/on-designing-better-women-in-games-ebe785d8689)
- Advice to design a female character "like you'd design anybody else" (snippet) — [Game Developer: Don't overthink female characters](https://gamedeveloper.com/business/don-t-overthink-female-characters-)
- Tense or strong shapes use straighter segments, sharper corners and clenched hands; relaxed shapes use S-curves, dropped shoulders and open hands — [Cursa](https://cursa.app/en/page/character-animation-starter-kit-readable-poses-silhouettes-and-line-of-action)

### Inferences
- Do (strong and classy): feet planted at shoulder width or wider, toes slightly out, weight visibly on the floor. Shoulders level or one slightly raised, chest open. Hips mostly square or a modest contrapposto. Arms away from the torso (open negative space). Purposeful hands. Head level or chin slightly up, eyes to camera.
- Classic confident poses: hands on hips (elbows wide and offset), arms crossed (one hand higher, shoulders back, weight on one leg), pointing forward (arm and line of action aligned, other arm back for counterbalance), a weapon held across the body or resting on the shoulder, a fist raised at the end of the line of action.
- Don't (reads coy, passive or sexualized): knees together or crossed with toes in, a deep hip pop combined with a back arch, arms squeezed in toward the chest, hands touching the face or lips, chin down with eyes looking up, an over-the-shoulder look with the body turned away. Also avoid camera angles chosen to frame the chest or hips.
- Keep elegance, not sexualisation: an S-curve and a modest hip shift are fine and read as poise when the shoulders are back, the stance is grounded and the gaze is direct. The cue that flips it is the combination of an exaggerated arch, inward limbs and a deferential head angle.
- Rule for the whole cast: a strong pose should work for any gender of character. If a pose would look odd on a male character of the same role, rethink it. This is a common industry heuristic, not directly sourced here.

### Gaps
- No GDC talk or official art-direction document with explicit "power pose" rules for women was retrievable. ESRB and PEGI rating texts were not checked for pose-specific language.

## 8. Female athletic (5.5 to 6.5 heads) versus chibi; exaggeration in stylized or anime 3D

### Takeaway
Stylized proportions allow and need more exaggeration. The fewer heads tall, the harder you push the line of action and the bigger and simpler the gestures. Chibi poses rely on big head tilts and whole-limb shapes because limbs are short and fingers are barely readable. Athletic 5.5 to 6.5 head figures can carry subtler contrapposto, torsion and hand nuance.

### Cited Findings
- No mandatory chibi ratio exists; about 2 heads is a common start, about 1.5 is more mascot-like. Other sources cite 1 to 4 heads. Standard anime characters are about 6 to 7 heads (snippets) — [PoseMyArt: chibi dynamic poses](https://posemy.art/blog/chibi-drawing-dynamic-poses/); [Clip Studio Tips: best way to pose chibi](https://tips.clip-studio.com/de-de/articles/4856?org=1)
- Stylized proportions allow pushing a pose much further than a realistic character without it looking unnatural; in 3D, test extreme key poses for deformation (snippet) — [Tripo3D: 3D anime style guide](https://www.tripo3d.ai/vi/blog/explore/3d-anime-style-guide)
- Group hair into clear masses and check the pose as a black fill (snippet) — [Clip Studio Tips: General tips on chibi art](https://tips.clip-studio.com/ja-jp/articles/4897?org=1)
- Push the lean and curves further than realistic — [PoseMyArt dynamic poses](https://posemy.art/blog/how-to-draw-dynamic-poses-guide/); push the pose slightly further once it works — [Poser](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- In stylized work, group and simplify fingers for a dynamic silhouette — [AnimSchool](https://blog.animschool.edu/tag/hand-posing/)

### Inferences
- For a 5.5 to 6.5 head athletic woman: use real-world balance and contrapposto, visible torso torsion, and individual finger poses. Exaggerate the line of action perhaps 10 to 30 percent beyond life (a judgement call, not a sourced figure).
- For chibi: the head is a major silhouette mass, so head tilt is the main attitude carrier. Use wide stances, limbs fully away from the body, mitten or grouped hands, and big readable props.
- In both, secondary elements (hair, ponytails, capes, sashes) should follow the line of action and trail the motion; static hair kills a dynamic pose — [PoseMyArt](https://posemy.art/blog/how-to-draw-dynamic-poses-guide/)

### Gaps
- No rigorous source on how head ratio changes joint range in 3D rigs; one super-deformed manga text claims smaller head ratios move more freely, unverified.

## 9. Common beginner mistakes posing 3D characters, and fixes

### Takeaway
Most bad 3D poses come from the rig default: straight spine, level hips and shoulders, parallel feet, flat hands, head facing forward, and a camera-agnostic pose. Further failures are floating or sliding feet from FK legs, mesh intersections and over-twisted joints.

### Cited Findings
- Straight rigid spines look artificial; hips and feet overlooked give weightless poses; parallel feet look stiff; enable joint limits and ease back extreme twists that distort the mesh — [Poser](https://www.posersoftware.com/article/1093/from-stiff-to-stylish-essential-tips-for-better-poses)
- Blender workflow: strike the pose with IK controls, then use tweak bones to clean up bending and deformation. With IK legs, moving the hips keeps the feet in place; posing FK leg bones makes the feet drift (snippets, Blender Artists forum) — [Blender Artists: Posing practice](https://blenderartists.org/t/posing-practice/1639143.md); [Blender Artists: IK crouching](https://blenderartists.org/t/ik-question-on-crouching/600814)
- Mirror (X-axis) settings are per mode in Blender; turning mirror on in Edit mode does not affect Pose mode (snippet) — [Blender Artists search result summary](https://blenderartists.org/t/posing-practice/1639143.md)
- Keeping Limit Rotation constraints on IK-driven bones is a known problem source, and twist bones may not work with pole targets (snippet, DAZ importer issue) — [Bitbucket: Diffeomorphic import_daz issue 1418](https://bitbucket.org/Diffeomorphic/import_daz/issues/1418/)
- Don't draw foreshortened limbs full length; don't leave hair and clothing static; don't let limbs merge into the torso — [PoseMyArt](https://posemy.art/blog/how-to-draw-dynamic-poses-guide/)
- Do work fast: "try to get a pose done in as little time as possible" rather than over-analysing (Bader Badruddin) — [Creative Bloq: Easy posing techniques for 3D models](https://www.creativebloq.com/how-to/easy-posing-techniques-for-3d-models)

### Inferences
Mistake, then fix (Blender):
- Floating or sinking feet: use IK foot controls, snap the soles to the floor plane (z=0), and check from the side view that heel and toe contact the ground. For a lifted heel, keep the ball of the foot on the floor.
- Stiff spine: distribute bend and twist across every spine bone; check the curve from side and top.
- Broken wrist: keep the wrist roughly in line with the forearm; check from two views.
- Hyperextended or locked knees and elbows: leave a few degrees of bend unless deliberately locked. Check that the IK pole target points knees over the toes.
- Intersections: orbit 360 degrees around the character. Fix hand-into-hip, arm-into-breast or chest, and thigh-into-thigh by moving the limb, not hiding it. Even if hidden from the main camera, intersections show in other views and in shadows.
- Shoulder collapse when raising arms: raise the clavicle or shoulder bone as well as the upper arm once the arm goes above about 90 degrees. This is standard anatomy practice, not sourced here.
- Lack of overlap: hair, ponytail, cloth tails and accessories should lag behind or follow the line of action, not sit in rest position.
- Twinning: never mirror-paste a pose without then breaking each side.
- Pose built in the wrong view: pose in the camera view at final focal length, then confirm in ortho views for balance.

### Gaps
- Blender Studio's posing and animation-fundamentals course pages were found but not fetched, so no Blender Studio-specific rules are quoted.

---

## Appendix: Blender posing checklist (synthesised from the findings above)

1. Story: can the pose be summed up in one sentence ("she's daring you to try")? [Cursa]
2. Line of action: one C or S curve from the support foot to the head or leading hand; spine bend spread over all spine bones. [PoseMyArt, Cursa]
3. Weight: centre of gravity over the support foot (front and side ortho); the hip is up on the weight side and the shoulder down on that side. [Animator Island, Poser]
4. Torsion: pelvis, ribcage and head each at a different angle; pinch side versus stretch side. [Proko]
5. Feet: planted with IK, no float or sink, not parallel, stance width fits the attitude. [Poser, Blender Artists]
6. Silhouette: flat black, single colour, through the game camera at thumbnail size. Arms and legs separated from the torso; gaps of varied size. [Cursa, PoseMyArt]
7. Tangents: no near-touching edges (hand to rib, elbow to waist, jaw to shoulder, foot to ground line). [Cursa]
8. Twinning: left and right differ in height, bend, depth and hand shape. [Animator Island, Poser]
9. Hands: fingers fanned in an arc with overlap; curl at the first two joints; uneven knuckles; wrist in line; purposeful shape. [AnimSchool]
10. Head: tilt and chin chosen for the attitude, eyes locked on the target, no jaw-shoulder tangent. [Poser, Peachpit snippet]
11. Teen 12+ and classy: grounded, open-chest, direct gaze; no inward-pressed arms, crossed knees or arch-plus-hip-pop combinations; the camera doesn't frame the chest or hips. [Tracer case, Medium critique]
12. Secondary: hair and cloth follow the line of action. [PoseMyArt]
13. Clean-up: orbit 360 degrees for intersections and joint distortion; check mirrored view; push the exaggeration one notch, then stop. [Poser]
