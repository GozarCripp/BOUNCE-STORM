using UnityEngine;
using UnityEditor;
using UnityEditor.Animations;
using System.Linq;
using BounceStorm.Art;
using BounceStorm.Gameplay;

// Animator controllers for the player and the three bosses, built from the clips import_anims.cs makes,
// and assigned to each *_Model prefab. Also puts Player_Model into the open Stage scene in place of the
// placeholder ball (kept, switched off). Safe to rerun; rerun swap_bosses.cs afterwards if a boss prefab changed.
//   Boss:   Intro (start) -> Idle; trigger Hit -> Hit -> Idle; trigger Defeat -> Defeat (holds).
//   Player: Move (LeanLeft / Idle / LeanRight blended by float Lean -1..1); Hit and Defeat as the bosses.
const string Chars = "Assets/_Game/Art/Characters";
AnimationClip Clip(string who, string name) =>
    AssetDatabase.LoadAllAssetsAtPath($"{Chars}/{who}/Animations/{who}@{name}.fbx").OfType<AnimationClip>().First(c => !c.name.StartsWith("__preview__"));

AnimatorController Make(string who, bool player)
{
    string path = $"{Chars}/{who}/Animations/{who}.controller";
    AssetDatabase.DeleteAsset(path);
    var ac = AnimatorController.CreateAnimatorControllerAtPath(path);
    ac.AddParameter("Hit", AnimatorControllerParameterType.Trigger);
    ac.AddParameter("Defeat", AnimatorControllerParameterType.Trigger);
    var sm = ac.layers[0].stateMachine;
    AnimatorState rest;
    if (player)
    {
        ac.AddParameter("Lean", AnimatorControllerParameterType.Float);
        rest = ac.CreateBlendTreeInController("Move", out BlendTree tree);
        tree.blendParameter = "Lean";
        tree.useAutomaticThresholds = false;
        tree.AddChild(Clip(who, "LeanLeft"), -1f);
        tree.AddChild(Clip(who, "Idle"), 0f);
        tree.AddChild(Clip(who, "LeanRight"), 1f);
    }
    else
    {
        var intro = sm.AddState("Intro"); intro.motion = Clip(who, "Intro");
        rest = sm.AddState("Idle"); rest.motion = Clip(who, "Idle");
        sm.defaultState = intro;
        var toIdle = intro.AddTransition(rest); toIdle.hasExitTime = true; toIdle.exitTime = 1f; toIdle.duration = 0.3f; toIdle.hasFixedDuration = true;
    }
    var hit = sm.AddState("Hit"); hit.motion = Clip(who, "Hit");
    var defeat = sm.AddState("Defeat"); defeat.motion = Clip(who, "Defeat");
    var anyHit = sm.AddAnyStateTransition(hit); anyHit.AddCondition(AnimatorConditionMode.If, 0, "Hit"); anyHit.duration = 0.06f; anyHit.hasFixedDuration = true; anyHit.canTransitionToSelf = true;
    var back = hit.AddTransition(rest); back.hasExitTime = true; back.exitTime = 0.9f; back.duration = 0.12f; back.hasFixedDuration = true;
    var anyDefeat = sm.AddAnyStateTransition(defeat); anyDefeat.AddCondition(AnimatorConditionMode.If, 0, "Defeat"); anyDefeat.duration = 0.08f; anyDefeat.hasFixedDuration = true; anyDefeat.canTransitionToSelf = false;

    string prefabPath = $"{Chars}/{who}/{who}_Model.prefab";
    var root = PrefabUtility.LoadPrefabContents(prefabPath);
    var anim = root.GetComponent<Animator>();
    anim.runtimeAnimatorController = ac;
    anim.applyRootMotion = false;
    anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
    if (player && root.GetComponent<PlayerAnim>() == null) root.AddComponent<PlayerAnim>();
    PrefabUtility.SaveAsPrefabAsset(root, prefabPath);
    PrefabUtility.UnloadPrefabContents(root);
    return ac;
}

Make("Player", true);
foreach (var b in new[] { "Boss1", "Boss2", "Boss3" }) Make(b, false);
AssetDatabase.SaveAssets();

// ---- player model into the Stage scene ---------------------------------------------------
const float S = 7.8f / 1.73f;    // placeholder height / model height
var pc = Object.FindAnyObjectByType<PlayerController>();
var visual = pc.transform.Find("Visual");
foreach (var n in new[] { "Body", "Head" }) { var t = visual.Find(n); if (t != null) t.gameObject.SetActive(false); }
var old = visual.Find("Model"); if (old != null) Object.DestroyImmediate(old.gameObject);
var v = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>($"{Chars}/Player/Player_Model.prefab"), visual);
v.name = "Model";
v.transform.localPosition = Vector3.zero;
v.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);   // the model faces -Z; she flies up the screen (+Z)
v.transform.localScale = Vector3.one * S;
foreach (var sb in v.GetComponents<SpringBones>())   // spring sizes are world units
{
    sb.leafLength *= S;
    if (sb.colliders != null)
        for (int i = 0; i < sb.colliders.Length; i++) { var c = sb.colliders[i]; c.radius *= S; sb.colliders[i] = c; }
}
var hb = pc.GetComponent<PlayerHitbox>();
hb.BlinkRenderers = v.GetComponentsInChildren<Renderer>();
EditorUtility.SetDirty(hb);
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(pc.gameObject.scene);
UnityEditor.SceneManagement.EditorSceneManager.SaveScene(pc.gameObject.scene);
return $"controllers made; player model in {pc.gameObject.scene.name} at x{S:F2}, blink renderers {hb.BlinkRenderers.Length}";
