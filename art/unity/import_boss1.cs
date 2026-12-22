using UnityEngine;
using UnityEditor;
using System.Linq;

const string Dir = "Assets/_Game/Art/Characters/Boss1";
const string Fbx = Dir + "/Boss1.fbx";
AssetDatabase.Refresh();

// Atlases: sRGB colour textures, no mips needed beyond default, clamp to avoid seams bleeding at atlas edges
foreach (var t in new[] { "boss1_skin_atlas", "boss1_gear_atlas" })
{
    var ti = (TextureImporter)AssetImporter.GetAtPath($"{Dir}/Textures/{t}.png");
    ti.sRGBTexture = true; ti.wrapMode = TextureWrapMode.Clamp; ti.maxTextureSize = 1024;
    ti.SaveAndReimport();
}

// Toon materials (BounceStorm/Toon has the lit bands and the screen-space outline)
if (!AssetDatabase.IsValidFolder(Dir + "/Materials")) AssetDatabase.CreateFolder(Dir, "Materials");
var shader = Shader.Find("BounceStorm/Toon");
Material Mat(string name, Color c, string tex)
{
    var path = $"{Dir}/Materials/{name}.mat";
    var m = AssetDatabase.LoadAssetAtPath<Material>(path);
    if (m == null) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
    m.shader = shader;
    m.SetColor("_BaseColor", c);
    m.SetTexture("_BaseMap", tex == null ? null : AssetDatabase.LoadAssetAtPath<Texture2D>($"{Dir}/Textures/{tex}.png"));
    m.SetFloat("_OutlineWidth", 2f);
    EditorUtility.SetDirty(m);
    return m;
}
var skin = Mat("Boss1_Skin", Color.white, "boss1_skin_atlas");
var hair = Mat("Boss1_Hair", new Color(0.949f, 0.890f, 0.651f) /* F2E3A6, same colour space as the player hair */, null);
var outfit = Mat("Boss1_Gear", Color.white, "boss1_gear_atlas");
AssetDatabase.SaveAssets();

// Model import: Humanoid avatar from this model, Blender's axes baked, no animation, our materials
var mi = (ModelImporter)AssetImporter.GetAtPath(Fbx);
mi.bakeAxisConversion = true;
mi.globalScale = 1f;
mi.useFileScale = true;
mi.importAnimation = false;
mi.importBlendShapes = false;
mi.importCameras = false;
mi.importLights = false;
mi.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
mi.animationType = ModelImporterAnimationType.Human;
mi.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
mi.optimizeGameObjects = false;
mi.skinWeights = ModelImporterSkinWeights.Standard; // 4 bones
mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), "Game_Skin"), skin);
mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), "Game_Hair"), hair);
mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), "Game_Gear"), outfit);
mi.SaveAndReimport();

// Unity's auto-mapper leaves out the lower legs (the boss mesh has no shins below the water line), so map
// every Humanoid bone by name: the skeleton uses Unity's own HumanBodyBones names.
{
    var names = AssetDatabase.LoadAssetAtPath<GameObject>(Fbx).GetComponentsInChildren<Transform>().Select(x => x.name).ToHashSet();
    var hdesc = mi.humanDescription;
    hdesc.human = HumanTrait.BoneName.Where(h => names.Contains(h.Replace(" ", "")))
        .Select(h => new HumanBone { humanName = h, boneName = h.Replace(" ", ""), limit = new HumanLimit { useDefaultValues = true } }).ToArray();
    mi.humanDescription = hdesc;
    mi.SaveAndReimport();
}

var avatar = AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<Avatar>().FirstOrDefault();
var hd = avatar != null ? avatar.humanDescription : default;
var smr = AssetDatabase.LoadAssetAtPath<GameObject>(Fbx).GetComponentInChildren<SkinnedMeshRenderer>();
var mapped = hd.human.Select(h => h.humanName + "=" + h.boneName).ToArray();
var mismatched = hd.human.Where(h => h.humanName.Replace(" ", "") != h.boneName).Select(h => h.humanName + "=" + h.boneName).ToArray();
var required = HumanTrait.BoneName.Where((n, i) => HumanTrait.RequiredBone(i)).ToArray();
var missingRequired = required.Where(r => !hd.human.Any(h => h.humanName == r)).ToArray();
$"avatar={(avatar != null)} valid={avatar?.isValid} human={avatar?.isHuman} mapped={mapped.Length} missingRequired=[{string.Join(",", missingRequired)}] mismatched=[{string.Join(",", mismatched)}] smrBones={smr.bones.Length} mats=[{string.Join(",", smr.sharedMaterials.Select(m => m.name))}] verts={smr.sharedMesh.vertexCount} tris={smr.sharedMesh.triangles.Length / 3} bounds={smr.sharedMesh.bounds.size}"
