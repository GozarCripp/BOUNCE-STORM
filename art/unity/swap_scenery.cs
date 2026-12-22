// Swaps the Blender scenery (Assets/_Game/Art/Scenery/*.fbx) in for the procedural meshes under Scenery in
// Stage.unity: islands (sand, palms, umbrella, towel, ball, net, rocks) and floats (buoys, swim rings).
// Every placement keeps the browser numbers the scene already uses. Each model sits in a wrapper that holds
// the browser placement and a (s, s, -s) scale (the FBXs come in as the browser's coordinates mirrored in
// z, and Scenery's roots mirror z again); the FBX instance inside keeps its own import transform.
// Safe to rerun: it also re-places models it placed before, and leaves wrapped ones alone.
// Refuses to run if Stage.unity has unsaved changes (they would be saved with it).
// Run: unity command script eval --project-path unity --file art/unity/swap_scenery.cs
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;
using System.Linq;

const string Dir = "Assets/_Game/Art/Scenery/";
var sc = SceneManager.GetSceneByPath("Assets/_Game/Scenes/Stage.unity");
string Run()
{
if (!sc.isLoaded) return "Stage.unity is not open";
if (sc.isDirty) return "Stage.unity has unsaved changes: save or discard them first";
if (EditorApplication.isPlaying) return "leave play mode first";
var scen = sc.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<BounceStorm.Art.Scenery>(true)).First();
var log = new System.Collections.Generic.List<string>();

GameObject Put(string model, Transform parent, Vector3 pos, Quaternion rot, float s)
{
    var wrap = new GameObject(model).transform;
    wrap.SetParent(parent, false);
    wrap.localPosition = pos;
    wrap.localRotation = rot;
    wrap.localScale = new Vector3(s, s, -s);
    var asset = AssetDatabase.LoadAssetAtPath<GameObject>(Dir + model + ".fbx");
    return (GameObject)PrefabUtility.InstantiatePrefab(asset, wrap);
}
bool IsWrapped(Transform t) => !PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject) && t.childCount == 1
                               && PrefabUtility.IsAnyPrefabInstanceRoot(t.GetChild(0).gameObject);
bool IsOurs(Transform t) => PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)
                            && AssetDatabase.GetAssetPath(PrefabUtility.GetCorrespondingObjectFromSource(t.gameObject)).StartsWith(Dir);

for (int i = 0; i < scen.Islands.Length; i++)
{
    var root = scen.Islands[i].Root;
    int placed = 0, removed = 0;
    foreach (var t in root.Cast<Transform>().ToArray())
    {
        if (IsWrapped(t)) continue;
        var lp = t.localPosition; var lr = t.localRotation; float s = Mathf.Abs(t.localScale.x);
        string model = null;
        if (IsOurs(t)) { model = t.name; }            // placed by the first version of this script
        else switch (t.name)
        {
            case "Sand": model = "Island" + (i + 1); break;
            case "Palm": case "Umbrella": case "Towel": model = t.name; break;
            case "Beach Ball": model = "BeachBall"; lp -= new Vector3(0, 0.5f, 0); break;   // ours stands on its foot
            case "Volleyball Net": model = "VolleyballNet"; break;
        }
        if (model != null) { Put(model, root, lp, lr, model.StartsWith("Island") ? 1f : s); placed++; }
        Object.DestroyImmediate(t.gameObject);   // rocks are in the island models now
        removed++;
    }
    log.Add($"{root.name}: placed {placed}, removed {removed}");
}

var floats = scen.Floaters;
for (int i = 0; i < floats.Length; i++)
{
    var f = floats[i];
    var kids = f.Root.Cast<Transform>().ToArray();
    if (kids.Length == 1 && IsWrapped(kids[0])) { log.Add($"{f.Root.name} {i}: already wrapped"); continue; }
    bool buoy = f.Lamp != null || kids.Any(t => t.name == "Buoy");
    var ringSrc = kids.FirstOrDefault(t => t.name == "Ring" || t.name.StartsWith("SwimRing"));
    var rot = ringSrc != null ? ringSrc.localRotation : Quaternion.identity;
    foreach (var t in kids) Object.DestroyImmediate(t.gameObject);
    if (buoy)
    {
        var b = Put("Buoy", f.Root, Vector3.zero, Quaternion.identity, 1f);
        f.Lamp = b.GetComponentsInChildren<Transform>().First(t => t.name == "Buoy_Lamp").gameObject;
    }
    else Put(i % 3 == 1 ? "SwimRing_Aqua" : "SwimRing_Sun", f.Root, Vector3.zero, rot, 1f);   // mkFloat: i % 3 == 1 aqua, 2 sunshine
    floats[i] = f;
    log.Add($"{f.Root.name} {i}: {(buoy ? "buoy, lamp " + f.Lamp.name : "swim ring")}");
}
scen.Floaters = floats;
EditorUtility.SetDirty(scen);
EditorSceneManager.MarkSceneDirty(sc);
bool saved = EditorSceneManager.SaveScene(sc);
log.Add($"saved={saved}");
return string.Join("\n", log);
}
Run()
