using UnityEngine;
using BounceStorm.Gameplay;

namespace BounceStorm.Art
{
    // Drives the water shader (BounceStorm/Water), like the browser's shared uniforms:
    //   _WaterT       time in browser frames (bgY); follows Time.timeScale, so slow motion slows the sea
    //   _WaterScroll  how far the sea has scrolled towards the camera (bgY * 0.11)
    //   _WaterIslands up to 3 islands (Unity centre x, z, radius x, radius z) for the shallow tint and foam
    // WaveHeight gives the same surface height on the CPU, for floating props.
    [ExecuteAlways]
    public class WaterSurface : MonoBehaviour
    {
        [System.Serializable]
        public struct IslandRef
        {
            public Transform Centre;
            public Vector2 Radius;   // world units across x and z (browser rx, rz)
        }

        public IslandRef[] Islands = new IslandRef[0];
        [Tooltip("Browser scroll per frame (bgY * 0.11).")]
        public float ScrollPerFrame = 0.11f;

        public static float Frames { get; private set; }

        static readonly int TimeId = Shader.PropertyToID("_WaterT");
        static readonly int ScrollId = Shader.PropertyToID("_WaterScroll");
        static readonly int IslandsId = Shader.PropertyToID("_WaterIslands");
        readonly Vector4[] _islands = new Vector4[3];

        // [dirX, dirZ, k, amp, speed] in browser coordinates; mirrors Water.shader.
        static readonly float[,] Waves =
        {
            { 0f, 1f, 0.16f, 0.32f, 0.035f },
            { 0.8f, 0.6f, 0.21f, 0.18f, 0.05f },
            { -0.7f, 0.71f, 0.12f, 0.25f, 0.022f },
            { 0.3f, -0.95f, 0.37f, 0.08f, 0.07f },
        };

        void OnEnable() => Push();

        void Update()
        {
            if (Application.isPlaying) Frames += Time.deltaTime * Playfield.FrameRate;
            Push();
        }

        void Push()
        {
            Shader.SetGlobalFloat(TimeId, Frames);
            Shader.SetGlobalFloat(ScrollId, Frames * ScrollPerFrame);
            for (int i = 0; i < _islands.Length; i++)
            {
                var isl = Islands != null && i < Islands.Length ? Islands[i] : default;
                _islands[i] = isl.Centre != null && isl.Centre.gameObject.activeInHierarchy
                    ? new Vector4(isl.Centre.position.x, isl.Centre.position.z, isl.Radius.x, isl.Radius.y)
                    : Vector4.zero;
            }
            Shader.SetGlobalVectorArray(IslandsId, _islands);
        }

        // Surface height above the water plane's rest height at a Unity world position.
        public static float WaveHeight(Vector3 world)
        {
            float x = world.x + 24f, z = 36f - world.z - Frames * 0.11f;
            float h = 0f;
            for (int i = 0; i < 4; i++)
                h += Waves[i, 3] * Mathf.Sin((Waves[i, 0] * x + Waves[i, 1] * z) * Waves[i, 2] - Frames * Waves[i, 4]);
            return h;
        }
    }
}
