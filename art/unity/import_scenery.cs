// Imports the scenery FBXs from art/blender/build_scenery.py (export_all) with Toon_VertexColour.
// Run: unity command script eval --project-path unity --file art/unity/import_scenery.cs
using UnityEngine;
using UnityEditor;
using System.Linq;

const string Dir = "Assets/_Game/Art/Scenery";
AssetDatabase.Refresh();
var toon = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Game/Materials/Toon_VertexColour.mat");
var lines = new System.Collections.Generic.List<string>();
foreach (var path in AssetDatabase.FindAssets("t:Model", new[] { Dir }).Select(AssetDatabase.GUIDToAssetPath))
{
    var mi = (ModelImporter)AssetImporter.GetAtPath(path);
    mi.bakeAxisConversion = true;
    mi.animationType = ModelImporterAnimationType.None;
    mi.importAnimation = false;
    mi.importBlendShapes = false;
    mi.importCameras = false;
    mi.importLights = false;
    mi.importVisibility = false;
    mi.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
    mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), "Scenery_VertexColour"), toon);
    mi.SaveAndReimport();
    var go = AssetDatabase.LoadAssetAtPath<GameObject>(path);
    var mfs = go.GetComponentsInChildren<MeshFilter>();
    lines.Add($"{go.name}: parts={mfs.Length} tris={mfs.Sum(m => m.sharedMesh.triangles.Length / 3)} colors={mfs.All(m => m.sharedMesh.colors.Length > 0)} " +
              $"mats=[{string.Join(",", go.GetComponentsInChildren<Renderer>().SelectMany(r => r.sharedMaterials).Select(m => m ? m.name : "null").Distinct())}] " +
              $"rootRot={go.transform.localEulerAngles:F0} children=[{string.Join(" ", go.GetComponentsInChildren<Transform>().Skip(1).Take(4).Select(t => t.name + "@" + t.localPosition.ToString("F2")))}]");
}
string.Join("\n", lines)
