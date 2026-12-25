using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.Linq;
using System.Collections.Generic;

// Check that every imported clip plays on its character's Humanoid avatar: each *_Model prefab is put in a
// preview scene (the open scene is untouched), each clip is sampled at 7 times, and the frames go into a
// filmstrip (one clip a row, same camera as the Blender filmstrips) next to a report of how far the bones
// turn and whether the root stays put. Run import_anims.cs first.
var sets = new[] {
    (name: "player", dir: "Assets/_Game/Art/Characters/Player", prefab: "Player_Model.prefab",
     cam: new Vector3(-3.3f, 1.9f, -3.9f), look: new Vector3(0.05f, 0.78f, 0.05f), fov: 30.2f, h: 420),
    (name: "boss1", dir: "Assets/_Game/Art/Characters/Boss1", prefab: "Boss1_Model.prefab",
     cam: new Vector3(-3.4f, 2.1f, -4.4f), look: new Vector3(0f, 1.36f, 0f), fov: 20.6f, h: 400),
    (name: "boss2", dir: "Assets/_Game/Art/Characters/Boss2", prefab: "Boss2_Model.prefab",
     cam: new Vector3(-3.4f, 2.1f, -4.4f), look: new Vector3(0f, 1.36f, 0f), fov: 20.6f, h: 400),
    (name: "boss3", dir: "Assets/_Game/Art/Characters/Boss3", prefab: "Boss3_Model.prefab",
     cam: new Vector3(-3.4f, 2.1f, -4.4f), look: new Vector3(0f, 1.36f, 0f), fov: 20.6f, h: 400),
};
const int W = 330, Cols = 7;
var report = new List<string>();
foreach (var set in sets)
{
    var clips = AssetDatabase.FindAssets("t:AnimationClip", new[] { set.dir + "/Animations" })
        .SelectMany(g => AssetDatabase.LoadAllAssetsAtPath(AssetDatabase.GUIDToAssetPath(g)).OfType<AnimationClip>())
        .Where(c => !c.name.StartsWith("__preview__")).OrderBy(c => c.name).ToArray();
    var scene = EditorSceneManager.NewPreviewScene();
    try
    {
        void Put(GameObject g) => UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(g, scene);
        var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>($"{set.dir}/{set.prefab}"), scene);
        var animator = go.GetComponentInChildren<Animator>();
        var bones = go.GetComponentsInChildren<Transform>();
        Transform B(string n) => bones.First(x => x.name == n);
        var watch = new[] { "Spine", "Head", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "LeftIndexProximal" }.Select(B).ToArray();

        var sun = new GameObject("Sun"); Put(sun);
        var l = sun.AddComponent<Light>(); l.type = LightType.Directional; l.intensity = 1.2f; sun.transform.rotation = Quaternion.Euler(40, 25, 0);
        var camGo = new GameObject("Cam"); Put(camGo);
        var cam = camGo.AddComponent<Camera>(); cam.scene = scene; cam.fieldOfView = set.fov;
        cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.55f, 0.8f, 0.95f);
        camGo.transform.position = set.cam; camGo.transform.LookAt(set.look);
        var rt = new RenderTexture(W, set.h, 24); cam.targetTexture = rt;
        var sheet = new Texture2D(W * Cols, set.h * clips.Length, TextureFormat.RGB24, false);
        var smr = go.GetComponentInChildren<SkinnedMeshRenderer>();
        var rootPos = go.transform.position; var rootRot = go.transform.rotation;

        for (int r = 0; r < clips.Length; r++)
        {
            var clip = clips[r];
            Quaternion[] first = null; var maxTurn = new float[watch.Length]; float rootDrift = 0, endGap = 0;
            for (int c = 0; c < Cols; c++)
            {
                float t = clip.length * c / (Cols - 1);
                clip.SampleAnimation(animator.gameObject, t);
                var now = watch.Select(b => b.localRotation).ToArray();
                if (first == null) first = now;
                for (int i = 0; i < watch.Length; i++) maxTurn[i] = Mathf.Max(maxTurn[i], Quaternion.Angle(first[i], now[i]));
                if (c == Cols - 1) endGap = Enumerable.Range(0, watch.Length).Max(i => Quaternion.Angle(first[i], now[i]));
                rootDrift = Mathf.Max(rootDrift, (go.transform.position - rootPos).magnitude + Quaternion.Angle(go.transform.rotation, rootRot));

                // skinned meshes don't update in a preview-scene render: bake the pose into a stand-in
                var baked = new Mesh(); smr.BakeMesh(baked);
                var stand = new GameObject("Baked"); Put(stand);
                stand.transform.SetPositionAndRotation(smr.transform.position, smr.transform.rotation);
                stand.AddComponent<MeshFilter>().sharedMesh = baked;
                stand.AddComponent<MeshRenderer>().sharedMaterials = smr.sharedMaterials;
                smr.enabled = false;
                cam.Render(); RenderTexture.active = rt;
                smr.enabled = true; Object.DestroyImmediate(stand); Object.DestroyImmediate(baked);
                var tex = new Texture2D(W, set.h, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, W, set.h), 0, 0); tex.Apply();
                sheet.SetPixels(c * W, (clips.Length - 1 - r) * set.h, W, set.h, tex.GetPixels());
                Object.DestroyImmediate(tex);
            }
            report.Add($"{clip.name}: human={clip.isHumanMotion} len={clip.length:F2}s loop={clip.isLooping} " +
                $"maxTurnDeg[{string.Join(" ", watch.Select((b, i) => $"{b.name}={maxTurn[i]:F0}"))}] endVsStartDeg={endGap:F1} rootDrift={rootDrift:F3}");
        }
        RenderTexture.active = null; cam.targetTexture = null; Object.DestroyImmediate(rt);
        sheet.Apply();
        var png = $"../art/renders/{set.name}_anims_unity_v1.png";
        System.IO.File.WriteAllBytes(png, sheet.EncodeToPNG());
        Object.DestroyImmediate(sheet);
        report.Add($"-> {png} rows(top to bottom)=[{string.Join(", ", clips.Select(c => c.name))}]");
    }
    finally { EditorSceneManager.ClosePreviewScene(scene); }
}
string.Join("\n", report)
