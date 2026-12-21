using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.Linq;
using BounceStorm.Art;

const string Path = "Assets/_Game/Art/Characters/Player/Player_Model.prefab";
var scene = EditorSceneManager.NewPreviewScene();
string report;
try
{
    var fbx = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/_Game/Art/Characters/Player/Player.fbx");
    var go = (GameObject)PrefabUtility.InstantiatePrefab(fbx, scene);
    go.name = "Player_Model";
    var t = go.GetComponentsInChildren<Transform>();
    Transform B(string n) => t.First(x => x.name == n);
    SpringBones.SphereCollider Sphere(string bone, Vector3 world, float r) =>
        new SpringBones.SphereCollider { bone = B(bone), offset = B(bone).InverseTransformPoint(world), radius = r };

    foreach (var s in go.GetComponents<SpringBones>()) Object.DestroyImmediate(s);

    // Ponytail: swings and trails, springs back, stays out of the head and the back
    var hair = go.AddComponent<SpringBones>();
    hair.roots = new[] { B("Ponytail1") };
    hair.stiffness = 10f; hair.drag = 0.4f; hair.gravity = new Vector3(0, -0.4f, 0);
    hair.maxAngle = 15f; hair.leafLength = 0.236f;
    hair.colliders = new[] {
        Sphere("Head", new Vector3(0, 1.493f, 0.005f), 0.10f),
        Sphere("UpperChest", new Vector3(0, 1.26f, 0.02f), 0.11f),
    };

    // Chest: toned down to a small, quick, cute bounce
    var jiggle = go.AddComponent<SpringBones>();
    jiggle.roots = new[] { B("LeftBreast"), B("RightBreast") };
    jiggle.stiffness = 22f; jiggle.drag = 0.3f; jiggle.gravity = new Vector3(0, -0.3f, 0);
    jiggle.maxAngle = 6f; jiggle.leafLength = 0.085f;

    PrefabUtility.SaveAsPrefabAsset(go, Path, out bool ok);
    report = $"saved={ok} springs={go.GetComponents<SpringBones>().Length}";
}
finally { EditorSceneManager.ClosePreviewScene(scene); }
report
