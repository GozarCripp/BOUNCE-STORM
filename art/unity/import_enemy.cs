// Imports an enemy FBX from art/blender/build_enemies.py and swaps it into the enemy's prefab.
// Run: unity command script eval --project-path unity --file art/unity/import_enemy.cs
// Edit NAME / PREFAB / SPINNER for the next enemy.
using UnityEngine;
using UnityEditor;
using System.Linq;

const string NAME = "BeachBallTurret";
const string PREFAB = "Assets/_Game/Prefabs/Enemies/Beach-ball turret.prefab";
const string SPINNER = "BeachBall";   // child that Enemy.Spinner turns (Saucer: "Saucer_Rotor", Flamingo: null)
string fbx = $"Assets/_Game/Art/Enemies/{NAME}.fbx";

AssetDatabase.Refresh();
var mi = (ModelImporter)AssetImporter.GetAtPath(fbx);
mi.animationType = ModelImporterAnimationType.None;
mi.importAnimation = false;
mi.importBlendShapes = false;
mi.importCameras = false;
mi.importLights = false;
mi.importVisibility = false;
mi.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), "Enemy_VertexColour"),
            AssetDatabase.LoadAssetAtPath<Material>("Assets/_Game/Materials/Toon_VertexColour.mat"));
mi.SaveAndReimport();

var model = AssetDatabase.LoadAssetAtPath<GameObject>(fbx);
var root = PrefabUtility.LoadPrefabContents(PREFAB);
string report;
try
{
    foreach (Transform c in root.transform.Cast<Transform>().ToArray())
        if (c.name.StartsWith("Visual")) Object.DestroyImmediate(c.gameObject);
    var vis = (GameObject)PrefabUtility.InstantiatePrefab(model, root.transform);
    vis.name = "Visual";
    vis.transform.localPosition = Vector3.zero;
    vis.transform.localRotation = Quaternion.identity;
    vis.transform.localScale = Vector3.one;
    var enemy = root.GetComponent<BounceStorm.Gameplay.Enemy>();
    enemy.Spinner = SPINNER == null ? null : vis.GetComponentsInChildren<Transform>().First(t => t.name == SPINNER);
    PrefabUtility.SaveAsPrefabAsset(root, PREFAB);
    var meshes = vis.GetComponentsInChildren<MeshFilter>();
    var b = vis.GetComponentsInChildren<Renderer>().Select(r => r.bounds).Aggregate((a, c) => { a.Encapsulate(c); return a; });
    report = $"spinner={enemy.Spinner?.name} meshes={meshes.Length} tris={meshes.Sum(m => m.sharedMesh.triangles.Length / 3)} " +
             $"colors={meshes.All(m => m.sharedMesh.colors.Length > 0)} mats=[{string.Join(",", vis.GetComponentsInChildren<Renderer>().SelectMany(r => r.sharedMaterials).Select(m => m.name).Distinct())}] " +
             $"bounds={b.size.ToString("F2")} spinnerPos={enemy.Spinner?.localPosition.ToString("F2")} visRot={(vis.transform.childCount > 0 ? vis.transform.GetChild(0).localEulerAngles : vis.transform.localEulerAngles)}";
}
finally { PrefabUtility.UnloadPrefabContents(root); }
report
