using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.Linq;
using BounceStorm.Art;

// Boss2_Model: Captain Coco-Bomba's FBX (skinned girl + rigid ring and turrets), unpacked so it can hold
//  * a yaw pivot per turret ("Yaw.L/R", +Z forward as Boss.cs aims it; the FBX head inside is turned 180°
//    because her cannons point -Z like her face),
//  * a resting pose saved on the bones (arms out on the tube; nothing animates her yet),
//  * spring bones on the cape of hair and the chest (sizes in metres, for scale 1).
// Built in a preview scene; the open scene is not touched. Rerun after every FBX export.
const string Path = "Assets/_Game/Art/Characters/Boss2/Boss2_Model.prefab";
var scene = EditorSceneManager.NewPreviewScene();
string report;
try
{
    var fbx = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/_Game/Art/Characters/Boss2/Boss2.fbx");
    var go = (GameObject)PrefabUtility.InstantiatePrefab(fbx, scene);
    PrefabUtility.UnpackPrefabInstance(go, PrefabUnpackMode.OutermostRoot, InteractionMode.AutomatedAction);
    go.name = "Boss2_Model";
    Transform B(string n) => go.GetComponentsInChildren<Transform>(true).First(x => x.name == n);

    // Turret yaw pivots
    foreach (var s in new[] { "L", "R" })
    {
        var head = B("Turret." + s);
        var yaw = new GameObject("Yaw." + s).transform;
        yaw.SetParent(head.parent, false);
        yaw.position = head.position;
        yaw.rotation = Quaternion.identity;
        head.SetParent(yaw, true);
        head.localRotation = Quaternion.Euler(0, 180, 0) * head.localRotation;
    }

    // Resting pose: upper arms out and down, forearms forward over the tube
    void Aim(string bone, string child, Vector3 dir)
    {
        var b = B(bone); var c = B(child);
        b.rotation = Quaternion.FromToRotation(c.position - b.position, dir.normalized) * b.rotation;
    }
    foreach (var (side, x) in new[] { ("Left", 1f), ("Right", -1f) })
    {
        Aim(side + "UpperArm", side + "LowerArm", new Vector3(x * 1f, -0.45f, -0.15f));
        Aim(side + "LowerArm", side + "Hand", new Vector3(x * 0.8f, -0.12f, -0.55f));
        Aim(side + "Hand", side + "MiddleProximal", new Vector3(x * 0.7f, -0.25f, -0.65f));
    }

    SpringBones.SphereCollider Sphere(string bone, Vector3 world, float r) =>
        new SpringBones.SphereCollider { bone = B(bone), offset = B(bone).InverseTransformPoint(world), radius = r };

    // Hip-length cape of hair: one heavy chain down her back, a slow swing, kept off the head and back
    var tails = go.AddComponent<SpringBones>();
    tails.roots = new[] { B("Cape1") };
    tails.stiffness = 10f; tails.drag = 0.5f; tails.gravity = new Vector3(0, -0.5f, 0);
    tails.maxAngle = 10f; tails.leafLength = 0.15f;
    tails.colliders = new[] {
        Sphere("Head", B("Head").position + new Vector3(0, 0.09f, 0), 0.10f),
        Sphere("UpperChest", B("UpperChest").position, 0.12f),
        Sphere("Spine", B("Spine").position, 0.11f),
    };

    // Chest: the player's small, quick bounce
    var jiggle = go.AddComponent<SpringBones>();
    jiggle.roots = new[] { B("LeftBreast"), B("RightBreast") };
    jiggle.stiffness = 22f; jiggle.drag = 0.3f; jiggle.gravity = new Vector3(0, -0.3f, 0);
    jiggle.maxAngle = 6f; jiggle.leafLength = 0.085f;

    PrefabUtility.SaveAsPrefabAsset(go, Path, out bool ok);
    var rends = go.GetComponentsInChildren<Renderer>().Select(r => $"{r.name}:{string.Join("/", r.sharedMaterials.Select(m => m.name))}");
    report = $"saved={ok} yaw=[{B("Yaw.L").position:F2} {B("Yaw.R").position:F2}] renderers=[{string.Join(", ", rends)}]";
}
finally { EditorSceneManager.ClosePreviewScene(scene); }
report
