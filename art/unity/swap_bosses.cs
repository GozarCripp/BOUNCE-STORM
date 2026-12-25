using UnityEngine;
using UnityEditor;
using System.Linq;
using BounceStorm.Art;
using BounceStorm.Gameplay;

// Puts Boss1_Model, Boss2_Model and Boss3_Model into Prefabs/Boss.prefab, each as swap_boss1.cs did for
// Boss 1 (ring outer radius 11.5 units, ring centre at the boss's origin, spring sizes scaled), and lists
// them in Boss.Models so Launch shows the stage's boss. Boss 1 is the one switched on in the prefab.
// Rerun after any boss model prefab changes.
const string BossPath = "Assets/_Game/Prefabs/Boss.prefab";
const float S = 11.5f / 1.12f;      // ring outer radius: browser units / metres
const float RingZ = 0.86f;          // ring centre height in the model, metres
var root = PrefabUtility.LoadPrefabContents(BossPath);
string report = "";
try
{
    var boss = root.GetComponent<Boss>();
    root.transform.Find("Visual (placeholder)").gameObject.SetActive(false);
    boss.Models = new Boss.Model[3];
    for (int n = 1; n <= 3; n++)
    {
        var old = root.transform.Find($"Visual (Boss{n})");
        if (old != null) Object.DestroyImmediate(old.gameObject);
        var model = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/_Game/Art/Characters/Boss{n}/Boss{n}_Model.prefab");
        var v = (GameObject)PrefabUtility.InstantiatePrefab(model, root.transform);
        v.name = $"Visual (Boss{n})";
        v.transform.localPosition = new Vector3(0, -RingZ * S, 0);
        v.transform.localRotation = Quaternion.identity;
        v.transform.localScale = Vector3.one * S;
        foreach (var sb in v.GetComponents<SpringBones>())   // spring sizes are world units
        {
            sb.leafLength *= S;
            if (sb.colliders != null)
                for (int i = 0; i < sb.colliders.Length; i++) { var c = sb.colliders[i]; c.radius *= S; sb.colliders[i] = c; }
        }
        var t = v.GetComponentsInChildren<Transform>(true);
        boss.Models[n - 1] = new Boss.Model
        {
            Root = v,
            Turrets = new[] { t.First(x => x.name == "Yaw.L"), t.First(x => x.name == "Yaw.R") },
            Rider = t.First(x => x.name == $"Boss{n}Skeleton"),
        };
        var b = v.GetComponentsInChildren<Renderer>().Aggregate(new Bounds(v.transform.position, Vector3.zero), (a, r) => { a.Encapsulate(r.bounds); return a; });
        report += $"Boss{n}: springs={v.GetComponents<SpringBones>().Length} size={b.size:F1}; ";
        v.SetActive(n == 1);
    }
    boss.Turrets = boss.Models[0].Turrets;
    boss.Rider = boss.Models[0].Rider;
    PrefabUtility.SaveAsPrefabAsset(root, BossPath, out bool ok);
    report += $"saved={ok}";
}
finally { PrefabUtility.UnloadPrefabContents(root); }
report
