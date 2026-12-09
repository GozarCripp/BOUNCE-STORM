using UnityEngine;

namespace BounceStorm.Art
{
    // Scrolls the browser's scenery past the camera, 1:1 with index.html:
    //   3 dune islands (with palms and beach props) and 6 floats (buoys and swim rings)
    //   loop every 150 units: z = ((phase + scroll) % 150) - 60 in browser coordinates.
    //   Floats bob on the water's wave height and tilt with its slope; buoy lamps blink.
    // Every root is built in browser coordinates and mirrored with a (1, 1, -1) scale,
    // so the browser's positions and rotations are used unchanged.
    [ExecuteAlways]
    public class Scenery : MonoBehaviour
    {
        [System.Serializable]
        public struct Island
        {
            public Transform Root;
            public float X, Phase;   // browser x and scroll phase
            public float RadiusX, RadiusZ;
        }

        [System.Serializable]
        public struct Floater
        {
            public Transform Root;
            public float X, Phase;
            public GameObject Lamp;  // buoys only
        }

        public WaterSurface Water;
        public Island[] Islands = new Island[0];
        public Floater[] Floaters = new Floater[0];
        public const float Loop = 150f;
        public float IslandY = -1.5f;
        public float FloatY = -1.6f;

        static readonly Vector3 Mirror = new Vector3(1f, 1f, -1f);

        void OnEnable()
        {
            if (Water == null) return;
            var refs = new WaterSurface.IslandRef[Islands.Length];
            for (int i = 0; i < Islands.Length; i++)
                refs[i] = new WaterSurface.IslandRef { Centre = Islands[i].Root, Radius = new Vector2(Islands[i].RadiusX, Islands[i].RadiusZ) };
            Water.Islands = refs;
        }

        // Browser z for a scrolling object; Unity z = 36 - this.
        static float BrowserZ(float phase) => Mathf.Repeat(phase + WaterSurface.Frames * 0.11f, Loop) - 60f;

        static Vector3 ToUnity(float x, float y, float z) => new Vector3(x - 24f, y, 36f - z);

        void LateUpdate()
        {
            foreach (var isl in Islands)
            {
                if (isl.Root == null) continue;
                isl.Root.position = ToUnity(isl.X, IslandY, BrowserZ(isl.Phase));
                isl.Root.localScale = Mirror;
            }

            bool lampOn = ((int)WaterSurface.Frames >> 5) % 2 == 0;
            foreach (var f in Floaters)
            {
                if (f.Root == null) continue;
                var p = ToUnity(f.X, 0f, BrowserZ(f.Phase));
                float h = WaterSurface.WaveHeight(p);
                float ahead = WaterSurface.WaveHeight(p - new Vector3(0f, 0f, 0.6f));   // browser z + 0.6
                float right = WaterSurface.WaveHeight(p + new Vector3(0.6f, 0f, 0f));
                float rx = (ahead - h) * 1.3f, rz = -(right - h) * 1.3f;              // browser rotation (XYZ)
                p.y = FloatY + h;
                f.Root.position = p;
                f.Root.localScale = Mirror;
                // Mirrored: Rx flips sign, Rz keeps it.
                f.Root.localRotation = Quaternion.AngleAxis(-rx * Mathf.Rad2Deg, Vector3.right) * Quaternion.AngleAxis(rz * Mathf.Rad2Deg, Vector3.forward);
                if (f.Lamp != null && f.Lamp.activeSelf != lampOn) f.Lamp.SetActive(lampOn);
            }
        }
    }
}
