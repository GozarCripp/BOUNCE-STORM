using UnityEngine;

namespace BounceStorm.Gameplay
{
    // An expanding flat ring on the playfield, fading as it grows (browser bomb wave:
    // a white ring from her position, radius +14 px per frame up to 700 px, opacity
    // 1 - r/700, ring width 10% of the radius). Reused for the smaller pink pop when
    // she is hit. Builds its own ring mesh; give it an unlit additive material.
    [RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public class ShockwaveRing : MonoBehaviour
    {
        public float Height = 3f;
        public const int Segments = 64;
        const float InnerRatio = 0.9f;

        float _radiusPx, _maxPx, _growPx;
        Color _color;
        MeshRenderer _renderer;
        MaterialPropertyBlock _mpb;
        static Mesh _mesh;
        static readonly int ColorId = Shader.PropertyToID("_Color");

        public bool Playing => _renderer != null && _renderer.enabled;

        void Awake()
        {
            GetComponent<MeshFilter>().sharedMesh = RingMesh();
            _renderer = GetComponent<MeshRenderer>();
            _renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _renderer.receiveShadows = false;
            _renderer.enabled = false;
            _mpb = new MaterialPropertyBlock();
        }

        // centre: world position on the playfield. Sizes in browser game pixels per 60 fps frame.
        public void Play(Vector3 centre, Color color, float maxRadiusPx = 700f, float growPxPerFrame = 14f)
        {
            transform.position = new Vector3(centre.x, Height, centre.z);
            _color = color;
            _maxPx = maxRadiusPx;
            _growPx = growPxPerFrame;
            _radiusPx = 0f;
            _renderer.enabled = true;
            Apply();
        }

        void Update()
        {
            if (!_renderer.enabled) return;
            _radiusPx += _growPx * Time.deltaTime * Playfield.FrameRate;
            if (_radiusPx >= _maxPx) { _renderer.enabled = false; return; }
            Apply();
        }

        void Apply()
        {
            float r = Mathf.Max(0.1f, _radiusPx * Playfield.UnitsPerGamePixel);
            transform.localScale = new Vector3(r, 1f, r);
            var c = _color;
            c.a *= Mathf.Max(0f, 1f - _radiusPx / _maxPx);
            _mpb.SetColor(ColorId, c);
            _renderer.SetPropertyBlock(_mpb);
        }

        static Mesh RingMesh()
        {
            if (_mesh != null) return _mesh;
            var v = new Vector3[Segments * 2];
            var n = new Vector3[Segments * 2];
            var t = new int[Segments * 12];   // both faces, so it shows from any side
            for (int i = 0; i < Segments; i++)
            {
                float a = i * Mathf.PI * 2f / Segments;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                v[i * 2] = d * InnerRatio;
                v[i * 2 + 1] = d;
                n[i * 2] = n[i * 2 + 1] = Vector3.up;
                int j = (i + 1) % Segments, k = i * 12;
                int i0 = i * 2, i1 = i * 2 + 1, j0 = j * 2, j1 = j * 2 + 1;
                t[k] = i0; t[k + 1] = j0; t[k + 2] = i1;
                t[k + 3] = i1; t[k + 4] = j0; t[k + 5] = j1;
                t[k + 6] = i0; t[k + 7] = i1; t[k + 8] = j0;
                t[k + 9] = i1; t[k + 10] = j1; t[k + 11] = j0;
            }
            _mesh = new Mesh { name = "Shockwave Ring", vertices = v, normals = n, triangles = t };
            _mesh.RecalculateBounds();
            return _mesh;
        }
    }
}
