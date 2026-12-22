using UnityEngine;
using UnityEditor;
using System.Linq;
using BounceStorm.Art;
using BounceStorm.Gameplay;

// Puts Boss1_Model into Prefabs/Boss.prefab at the browser boss's size: ring outer radius 11.5 units
// (placeholder Ring, 23 wide), turrets near ±12.8, ring centre at the boss's origin. The placeholder stays,
// switched off. Turrets = the model's yaw pivots, Rider = Boss1Skeleton (the girl bounces, the ring stays).
// The tint arrays still name the placeholder's renderers, so Aqua-Zeta keeps her own textures; stages 2
// and 3 show her too until their models exist (Phase 8).
const string BossPath = "Assets/_Game/Prefabs/Boss.prefab";
const float S = 11.5f / 1.12f;      // ring outer radius: browser units / metres
const float RingZ = 0.86f;          // ring centre height in the model, metres
var root = PrefabUtility.LoadPrefabContents(BossPath);
string report;
try
{
    var boss = root.GetComponent<Boss>();
    var placeholder = root.transform.Find("Visual (placeholder)");
    placeholder.gameObject.SetActive(false);
    var old = root.transform.Find("Visual (Boss1)");
    if (old != null) Object.DestroyImmediate(old.gameObject);

    var model = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/_Game/Art/Characters/Boss1/Boss1_Model.prefab");
    var v = (GameObject)PrefabUtility.InstantiatePrefab(model, root.transform);
    v.name = "Visual (Boss1)";
    v.transform.localPosition = new Vector3(0, -RingZ * S, 0);
    v.transform.localRotation = Quaternion.identity;
    v.transform.localScale = Vector3.one * S;

    // Spring sizes are world units: scale them with the model
    foreach (var sb in v.GetComponents<SpringBones>())
    {
        sb.leafLength *= S;
        if (sb.colliders != null)
            for (int i = 0; i < sb.colliders.Length; i++) { var c = sb.colliders[i]; c.radius *= S; sb.colliders[i] = c; }
    }

    var t = v.GetComponentsInChildren<Transform>(true);
    boss.Turrets = new[] { t.First(x => x.name == "Yaw.L"), t.First(x => x.name == "Yaw.R") };
    boss.Rider = t.First(x => x.name == "Boss1Skeleton");
    PrefabUtility.SaveAsPrefabAsset(root, BossPath, out bool ok);
    var b = v.GetComponentsInChildren<Renderer>().Aggregate(new Bounds(v.transform.position, Vector3.zero), (a, r) => { a.Encapsulate(r.bounds); return a; });
    report = $"saved={ok} turrets=[{string.Join(" ", boss.Turrets.Select(x => x.position.ToString("F1")))}] rider={boss.Rider.name} bounds c={b.center:F1} size={b.size:F1}";
}
finally { PrefabUtility.UnloadPrefabContents(root); }
report
