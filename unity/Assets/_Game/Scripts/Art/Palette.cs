using UnityEngine;

namespace BounceStorm.Art
{
    // BOUNCE STORM art bible
    // Style:  Cel-shaded anime beach shmup: two hard light bands, dark-plum outlines,
    //         candy-bright characters and bullets over glassy tropical water.
    // Palette: below. Every colour in the game reads from here (materials, fog,
    //         lights, particles, UI). No Color.gray, no default Lit material, no default sky.
    // Mood:   High tropical sun ahead over the horizon, rim-lighting everything that
    //         flies toward the player; cool teal shadow bounce off the water.
    //         Sunset and night re-tint the same rig.
    public static class Palette
    {
        static Color Hex(string hex) => ColorUtility.TryParseHtmlString(hex, out var c) ? c : Color.magenta;

        // Characters and gameplay (from the browser version)
        public static readonly Color HeroPink = Hex("#FF3D8B");     // player, boss bullets
        public static readonly Color HotPink = Hex("#FF2D95");      // UI buttons, highlights
        public static readonly Color Skin = Hex("#F0C3A0");         // character skin
        public static readonly Color Violet = Hex("#8A5CFF");       // enemy bullets
        public static readonly Color Sunshine = Hex("#FFE14D");     // accent: score, graze, pickups
        public static readonly Color Aqua = Hex("#52F2FF");         // player shots
        public static readonly Color Sand = Hex("#F2DEAE");         // islands, props
        public static readonly Color Palm = Hex("#7CFF4F");         // foliage

        // Toon system
        public static readonly Color Outline = Hex("#1B1036");      // darkest value, never black
        public static readonly Color ShadowTint = Hex("#6E7FB8");   // cool shadow multiplier
        public static readonly Color HitFlash = Hex("#FFFFFF");     // enemy hit flash, bullet cores
        public static readonly Color HitboxRim = Hex("#FF3D3D");    // red ring around the hitbox dot

        public struct StageLook
        {
            public string Name;
            public Color SkyTop, Horizon, Sun, WaterDeep, WaterShallow, AmbientSky, AmbientGround;
            public float SunIntensity, AmbientIntensity;
            public float SkySunIntensity;  // browser si: sun glow in the sky and on the water
            public Color Cloud;            // browser cl
            public float Exposure;         // browser ex, for the tonemapping pass
            public Vector3 SunDirection;   // direction the light travels (Unity space)
            public Vector3 SkySunDirection; // towards the visible sun disc in the sky
        }

        // Browser coordinates are right-handed with the camera looking down -Z;
        // Unity is left-handed looking down +Z, so Z is flipped.
        public static readonly StageLook Day = new StageLook
        {
            Name = "Day",
            SkyTop = Hex("#1C64D0"), Horizon = Hex("#A8DCFF"), Sun = Hex("#FFF1D6"),
            WaterDeep = Hex("#0A58A0"), WaterShallow = Hex("#36D6C8"),
            AmbientSky = Hex("#CFEEFF"), AmbientGround = Hex("#2A7A8A"),
            SunIntensity = 1.5f, AmbientIntensity = 0.55f, SkySunIntensity = 1.1f, Cloud = Hex("#FFFFFF"), Exposure = 0.75f,
            SunDirection = new Vector3(0.35f, -1.2f, -0.7f),
            SkySunDirection = new Vector3(-0.2f, 0.24f, 1f),
        };

        public static readonly StageLook Sunset = new StageLook
        {
            Name = "Sunset",
            SkyTop = Hex("#3A3A8A"), Horizon = Hex("#FFA070"), Sun = Hex("#FF9A50"),
            WaterDeep = Hex("#3A1A68"), WaterShallow = Hex("#40B8B0"),
            AmbientSky = Hex("#FFB090"), AmbientGround = Hex("#40205A"),
            SunIntensity = 1.7f, AmbientIntensity = 0.5f, SkySunIntensity = 1.6f, Cloud = Hex("#FFB8A0"), Exposure = 0.85f,
            SunDirection = new Vector3(-0.5f, -0.8f, -1f),
            SkySunDirection = new Vector3(0.15f, 0.06f, 1f),
        };

        public static readonly StageLook Night = new StageLook
        {
            Name = "Night",
            SkyTop = Hex("#060B2A"), Horizon = Hex("#2B2F6A"), Sun = Hex("#A8C4FF"),
            WaterDeep = Hex("#032448"), WaterShallow = Hex("#1AA79A"),
            AmbientSky = Hex("#5A6AB8"), AmbientGround = Hex("#0A1830"),
            SunIntensity = 1f, AmbientIntensity = 0.5f, SkySunIntensity = 0.9f, Cloud = Hex("#4A4F80"), Exposure = 1.1f,
            SunDirection = new Vector3(0.3f, -1f, -0.5f),
            SkySunDirection = new Vector3(-0.25f, 0.3f, 1f),
        };
    }
}
