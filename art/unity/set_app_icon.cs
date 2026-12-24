// Assigns the app icon in Player Settings: the 1024 px icon as the default, and the adaptive
// foreground/background pair for Android. Run from unity/ with the Editor open:
//   unity command script eval --project-path . --file ../art/unity/set_app_icon.cs
using UnityEditor;
using UnityEditor.Android;
using UnityEditor.Build;
using UnityEngine;

const string dir = "Assets/_Game/Art/Icon/";
var full = AssetDatabase.LoadAssetAtPath<Texture2D>(dir + "AppIcon_1024.png");
var fg = AssetDatabase.LoadAssetAtPath<Texture2D>(dir + "AppIcon_Adaptive_Foreground.png");
var bg = AssetDatabase.LoadAssetAtPath<Texture2D>(dir + "AppIcon_Adaptive_Background.png");
if (full == null || fg == null || bg == null) throw new System.Exception("Icon textures missing in " + dir);

PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { full }, IconKind.Any);

var adaptive = PlayerSettings.GetPlatformIcons(NamedBuildTarget.Android, AndroidPlatformIconKind.Adaptive);
foreach (var icon in adaptive) icon.SetTextures(bg, fg);   // layer 0 = background, layer 1 = foreground
PlayerSettings.SetPlatformIcons(NamedBuildTarget.Android, AndroidPlatformIconKind.Adaptive, adaptive);

AssetDatabase.SaveAssets();
return $"default icon set; {adaptive.Length} adaptive sizes set";
