using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.Linq;
using System.Collections.Generic;
using BounceStorm.Art;

var scene = EditorSceneManager.NewPreviewScene();
string outp = "art/renders/player_springs_v1.png";
string report = "";
try
{
    var prefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/_Game/Art/Characters/Player/Player_Model.prefab");
    var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
    var springs = go.GetComponents<SpringBones>();
    foreach (var s in springs) s.ResetPose();
    var t = go.GetComponentsInChildren<Transform>();
    Transform B(string n) => t.First(x => x.name == n);
    var watch = new[] { "Ponytail1", "Ponytail2", "Ponytail3", "Ponytail4", "LeftBreast", "RightBreast" }.Select(B).ToArray();
    var rest = watch.Select(b => b.localRotation).ToArray();

    void Put(GameObject g) => UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(g, scene);
    var sun = new GameObject("Sun"); Put(sun);
    var l = sun.AddComponent<Light>(); l.type = LightType.Directional; l.intensity = 1.2f; sun.transform.rotation = Quaternion.Euler(40, 150, 0);
    var camGo = new GameObject("Cam"); Put(camGo);
    var cam = camGo.AddComponent<Camera>(); cam.scene = scene; cam.fieldOfView = 26;
    cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.55f, 0.8f, 0.95f);
    const int W = 360, H = 560;
    var rt = new RenderTexture(W, H, 24); cam.targetTexture = rt;
    var frames = new List<Color[]>();
    float[] shots = { 0f, 0.10f, 0.20f, 0.30f, 0.45f, 0.70f, 1.20f };
    int shot = 0;

    // motion: dash 0.7 m to the right in 0.2 s and stop; small hop at 0.45 s
    float maxHair = 0, maxChest = 0, settle = 0;
    float dt = 1f / 60f;
    for (int f = 0; f <= 150; f++)
    {
        float time = f * dt;
        float x = Mathf.SmoothStep(0, 0.7f, Mathf.Clamp01(time / 0.2f));
        float hop = time > 0.45f && time < 0.75f ? Mathf.Sin((time - 0.45f) / 0.3f * Mathf.PI) * 0.12f : 0f;
        go.transform.position = new Vector3(x, hop, 0);
        foreach (var s in springs) s.Advance(dt);
        float hair = Quaternion.Angle(watch[3].rotation, watch[3].parent.rotation * rest[3]);
        hair = Mathf.Max(hair, Quaternion.Angle(watch[0].localRotation, rest[0]));
        float chest = Mathf.Max(Quaternion.Angle(watch[4].localRotation, rest[4]), Quaternion.Angle(watch[5].localRotation, rest[5]));
        maxHair = Mathf.Max(maxHair, hair); maxChest = Mathf.Max(maxChest, chest);
        if (hair > 2f || chest > 1f) settle = time;
        if (shot < shots.Length && time >= shots[shot] - 1e-4f)
        {
            shot++; report += $"t={time:F2} hair={hair:F1} chest={chest:F1} | ";
            var c = go.transform.position + new Vector3(0, 1.3f, 0);
            camGo.transform.position = c + new Vector3(0f, 0.2f, 2.6f);   // straight behind
            camGo.transform.position += new Vector3(0, 0, 0);
            camGo.transform.LookAt(c);
            var smr = go.GetComponentInChildren<SkinnedMeshRenderer>();
            var baked = new Mesh(); smr.BakeMesh(baked);
            var stand = new GameObject("Baked"); Put(stand);
            stand.transform.SetPositionAndRotation(smr.transform.position, smr.transform.rotation);
            stand.AddComponent<MeshFilter>().sharedMesh = baked;
            stand.AddComponent<MeshRenderer>().sharedMaterials = smr.sharedMaterials;
            smr.enabled = false;
            cam.Render(); RenderTexture.active = rt;
            smr.enabled = true; Object.DestroyImmediate(stand); Object.DestroyImmediate(baked);
            var tex = new Texture2D(W, H, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, W, H), 0, 0); tex.Apply();
            frames.Add(tex.GetPixels()); Object.DestroyImmediate(tex);
        }
    }
    RenderTexture.active = null; cam.targetTexture = null; Object.DestroyImmediate(rt);
    var strip = new Texture2D(W * frames.Count, H, TextureFormat.RGB24, false);
    for (int i = 0; i < frames.Count; i++) strip.SetPixels(i * W, 0, W, H, frames[i]);
    strip.Apply();
    System.IO.File.WriteAllBytes(outp, strip.EncodeToPNG());
    report += $"maxHairDeg={maxHair:F1} maxChestDeg={maxChest:F1} lastMovingAt={settle:F2}s (motion ends 0.75s)";
}
finally { EditorSceneManager.ClosePreviewScene(scene); }
report
