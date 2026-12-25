using UnityEngine;
using UnityEditor;
using System.Linq;
using System.Collections.Generic;

// Character animation clips: every "<Character>@<Clip>.fbx" in the characters' Animations folders (skeleton-only FBXs
// from art/blender/build_player_anims.py, build_boss1_anims.py and build_boss_anims.py) becomes one Humanoid clip named
// "<Character>_<Clip>", using the avatar of the character's own model FBX. Nothing moves the root: position and
// rotation are baked into the pose, so the game object stays where gameplay puts it. Safe to rerun after
// every export. Animator controllers are the code session's.
var sets = new[] {
    (dir: "Assets/_Game/Art/Characters/Player", model: "Player.fbx", loops: new[] { "Idle", "LeanLeft", "LeanRight" }),
    (dir: "Assets/_Game/Art/Characters/Boss1", model: "Boss1.fbx", loops: new[] { "Idle" }),
    (dir: "Assets/_Game/Art/Characters/Boss2", model: "Boss2.fbx", loops: new[] { "Idle" }),
    (dir: "Assets/_Game/Art/Characters/Boss3", model: "Boss3.fbx", loops: new[] { "Idle" }),
};
AssetDatabase.Refresh();
var report = new List<string>();
foreach (var set in sets)
{
    var avatar = AssetDatabase.LoadAllAssetsAtPath($"{set.dir}/{set.model}").OfType<Avatar>().First();
    foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { set.dir + "/Animations" }))
    {
        var path = AssetDatabase.GUIDToAssetPath(guid);
        var file = System.IO.Path.GetFileNameWithoutExtension(path);          // Player@Idle
        var clipName = file.Replace('@', '_');
        var mi = (ModelImporter)AssetImporter.GetAtPath(path);
        mi.bakeAxisConversion = true;                                         // as the model: same bone transforms
        mi.preserveHierarchy = true;                                          // keep the skeleton's own root node, as in the model (the avatar needs <Skeleton>/Hips)
        mi.globalScale = 1f;
        mi.useFileScale = true;
        mi.importCameras = false;
        mi.importLights = false;
        mi.importBlendShapes = false;
        mi.materialImportMode = ModelImporterMaterialImportMode.None;
        mi.animationType = ModelImporterAnimationType.Human;
        mi.avatarSetup = ModelImporterAvatarSetup.CopyFromOther;
        mi.sourceAvatar = avatar;
        mi.importAnimation = true;
        mi.animationCompression = ModelImporterAnimationCompression.KeyframeReduction;
        mi.SaveAndReimport();                                                 // takes are known after an import

        mi = (ModelImporter)AssetImporter.GetAtPath(path);
        var take = mi.defaultClipAnimations.First();
        take.name = clipName;
        take.loopTime = set.loops.Contains(file.Split('@')[1]);
        take.loopPose = false;                                                // the loops already close exactly
        take.lockRootRotation = true; take.keepOriginalOrientation = true;
        take.lockRootHeightY = true; take.keepOriginalPositionY = true;
        take.lockRootPositionXZ = true; take.keepOriginalPositionXZ = true;
        mi.clipAnimations = new[] { take };
        mi.SaveAndReimport();

        var clip = AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().FirstOrDefault(c => !c.name.StartsWith("__preview__"));
        report.Add(clip == null ? $"{file}: NO CLIP"
            : $"{clip.name}: human={clip.isHumanMotion} len={clip.length:F2}s fps={clip.frameRate:F0} loop={clip.isLooping}");
    }
}
string.Join("\n", report)
