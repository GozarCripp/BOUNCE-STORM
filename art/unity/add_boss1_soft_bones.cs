// Boss1_Model.prefab is an unpacked copy of Boss1.fbx (make_boss1_prefab.cs), so bones added to the FBX later do
// not reach it and its SkinnedMeshRenderer keeps the old bone list. This adds the model's missing bones (the
// soft-body bones SoftArmL / SoftArmR) under the same parents and re-lists the renderer's bones in the mesh's
// order. Everything already in the prefab keeps its place and its file IDs. Safe to rerun.
//
//   unity command script eval --caller plugin --skill unity-cli --project-path . --file ../art/unity/add_boss1_soft_bones.cs
using UnityEngine;
using UnityEditor;
using System.Linq;
using System.Collections.Generic;

const string PrefabPath = "Assets/_Game/Art/Characters/Boss1/Boss1_Model.prefab";
const string ModelPath = "Assets/_Game/Art/Characters/Boss1/Boss1.fbx";

AssetDatabase.ImportAsset(ModelPath, ImportAssetOptions.ForceUpdate);
var model = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
var modelSmr = model.GetComponentsInChildren<SkinnedMeshRenderer>(true).First();
var root = PrefabUtility.LoadPrefabContents(PrefabPath);
string report;
try
{
    var smr = root.GetComponentsInChildren<SkinnedMeshRenderer>(true).First(r => r.sharedMesh == modelSmr.sharedMesh);
    var have = new Dictionary<string, Transform>();
    foreach (var t in root.GetComponentsInChildren<Transform>(true))
        if (!have.ContainsKey(t.name)) have[t.name] = t;
    var added = new List<string>();
    foreach (var src in modelSmr.bones)                       // parents come before children in the mesh's list
    {
        if (have.ContainsKey(src.name)) continue;
        var t = new GameObject(src.name).transform;
        t.SetParent(have[src.parent.name], false);
        t.localPosition = src.localPosition; t.localRotation = src.localRotation; t.localScale = src.localScale;
        have[src.name] = t;
        added.Add(src.name + " under " + src.parent.name);
    }
    int before = smr.bones.Length;
    smr.bones = modelSmr.bones.Select(b => have[b.name]).ToArray();
    PrefabUtility.SaveAsPrefabAsset(root, PrefabPath, out bool ok);
    report = $"saved={ok} bones {before} -> {smr.bones.Length} (mesh bind poses {smr.sharedMesh.bindposes.Length}) added=[{string.Join(", ", added)}]";
}
finally { PrefabUtility.UnloadPrefabContents(root); }
report
