using System;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Every enemy and boss bullet in the game lives here: one fixed pool of
    // plain data (no GameObject per bullet), moved in one loop and drawn with
    // GPU instancing, so 1,800 bullets stay cheap on a phone.
    //
    // Browser values: up to 1,800 bullets; 3 kinds (pink, violet, yellow);
    // drawn as a 1.3-unit glow around a 0.65-unit white core, 3.2 units above the water.
    public class EnemyBullets : MonoBehaviour
    {
        public static EnemyBullets Instance { get; private set; }

        public const int Capacity = 1800;
        public const int KindCount = 3;

        [Header("Look")]
        public Mesh BulletMesh;
        [Tooltip("One glow material per kind: pink, violet, yellow.")]
        public Material[] GlowMaterials = new Material[KindCount];
        public Material CoreMaterial;
        public float GlowRadius = 1.3f;
        public float CoreRadius = 0.65f;
        public float Height = 3.2f;

        [Header("Speed")]
        [Tooltip("Multiplies every bullet's speed (browser BS: easier modes and later stages change it).")]
        public float SpeedScale = 1f;

        [Header("Limits (bullets outside are removed)")]
        public float MaxAbsX = 40f;
        public float MinZ = -55f;
        public float MaxZ = 60f;

        // Bullet data, structure-of-arrays. Live bullets are packed in [0, Count).
        readonly Vector2[] _pos = new Vector2[Capacity];      // x, z
        readonly Vector2[] _vel = new Vector2[Capacity];      // units per second
        readonly byte[] _kind = new byte[Capacity];
        readonly bool[] _grazed = new bool[Capacity];
        public int Count { get; private set; }

        // Draw buffers (instanced calls take at most 1023 matrices each).
        const int Batch = 1023;
        readonly Matrix4x4[] _coreBatch = new Matrix4x4[Batch];
        readonly Matrix4x4[][] _glowBatch = { new Matrix4x4[Batch], new Matrix4x4[Batch], new Matrix4x4[Batch] };
        readonly int[] _glowCount = new int[KindCount];

        // Raised by hit detection.
        public event Action<Vector3> PlayerHit;          // where she was hit
        public event Action<Vector3> Grazed;             // bullet position
        public event Action<int, bool> Cleared;          // how many, and whether the clear scores

        void OnEnable() => Instance = this;
        void OnDisable() { if (Instance == this) Instance = null; }

        // ---- Spawning -------------------------------------------------------------

        // angle: radians in the playfield plane, 0 = +X (right), PI/2 = +Z (up the screen).
        // speed: world units per second (use Playfield.Speed for browser px/frame).
        public bool Spawn(Vector3 position, float angle, float speed, int kind = 0)
        {
            if (Count >= Capacity) return false;
            int i = Count++;
            _pos[i] = new Vector2(position.x, position.z);
            float s = speed * SpeedScale;
            _vel[i] = new Vector2(Mathf.Cos(angle) * s, Mathf.Sin(angle) * s);
            _kind[i] = (byte)Mathf.Clamp(kind, 0, KindCount - 1);
            _grazed[i] = false;
            return true;
        }

        // Angle from a point towards a target (both world positions).
        public static float AimAngle(Vector3 from, Vector3 to) => Mathf.Atan2(to.z - from.z, to.x - from.x);

        // Removes every bullet. Returns how many there were.
        // scored: the clear pays 10 points a bullet (bomb, boss phase change, boss kill);
        // a hit on the player clears without scoring.
        public int ClearAll(bool scored = false)
        {
            int n = Count;
            Count = 0;
            Cleared?.Invoke(n, scored);
            return n;
        }

        // ---- Update ----------------------------------------------------------------

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            var hitbox = PlayerHitbox.Instance;
            // Grazes count even while she's invulnerable (browser); hits only when she can be hit.
            bool checkPlayer = hitbox != null && hitbox.isActiveAndEnabled;
            bool canHit = checkPlayer && hitbox.CanBeHit;
            Vector2 p = checkPlayer ? new Vector2(hitbox.transform.position.x, hitbox.transform.position.z) : default;
            float hitR = checkPlayer ? hitbox.HitRadius + hitbox.BulletRadius : 0f;
            float hitR2 = hitR * hitR;
            float grazeR2 = checkPlayer ? hitbox.GrazeRadius * hitbox.GrazeRadius : 0f;

            for (int i = Count - 1; i >= 0; i--)
            {
                Vector2 b = _pos[i] + _vel[i] * dt;
                _pos[i] = b;
                if (b.x < -MaxAbsX || b.x > MaxAbsX || b.y < MinZ || b.y > MaxZ)
                {
                    RemoveAt(i);
                    continue;
                }
                if (!checkPlayer) continue;

                float d2 = (b - p).sqrMagnitude;
                if (d2 < hitR2)
                {
                    if (!canHit) continue;          // passes through her; too close to count as a graze
                    Vector3 at = hitbox.transform.position;
                    PlayerHit?.Invoke(at);
                    hitbox.TakeHit();
                    return;                         // the hit clears the screen
                }
                if (!_grazed[i] && d2 < grazeR2)
                {
                    _grazed[i] = true;
                    Grazed?.Invoke(new Vector3(b.x, Height, b.y));
                }
            }
        }

        void RemoveAt(int i)
        {
            int last = --Count;
            _pos[i] = _pos[last];
            _vel[i] = _vel[last];
            _kind[i] = _kind[last];
            _grazed[i] = _grazed[last];
        }

        // ---- Drawing ---------------------------------------------------------------

        void LateUpdate()
        {
            if (BulletMesh == null || CoreMaterial == null || Count == 0) return;

            Vector3 glowScale = Vector3.one * (GlowRadius * 2f);   // unit sphere has radius 0.5
            Vector3 coreScale = Vector3.one * (CoreRadius * 2f);
            int[] glowCount = _glowCount;
            System.Array.Clear(glowCount, 0, KindCount);
            int coreCount = 0;

            for (int i = 0; i < Count; i++)
            {
                Vector3 pos = new Vector3(_pos[i].x, Height, _pos[i].y);
                int k = _kind[i];
                _glowBatch[k][glowCount[k]++] = Matrix4x4.TRS(pos, Quaternion.identity, glowScale);
                _coreBatch[coreCount++] = Matrix4x4.TRS(pos, Quaternion.identity, coreScale);
                if (glowCount[k] == Batch) { DrawGlow(k, Batch); glowCount[k] = 0; }
                if (coreCount == Batch) { Draw(CoreMaterial, _coreBatch, Batch); coreCount = 0; }
            }
            for (int k = 0; k < KindCount; k++)
                if (glowCount[k] > 0) DrawGlow(k, glowCount[k]);
            if (coreCount > 0) Draw(CoreMaterial, _coreBatch, coreCount);
        }

        void DrawGlow(int kind, int n)
        {
            var mat = kind < GlowMaterials.Length ? GlowMaterials[kind] : null;
            if (mat != null) Draw(mat, _glowBatch[kind], n);
        }

        void Draw(Material mat, Matrix4x4[] matrices, int n)
        {
            var rp = new RenderParams(mat)
            {
                shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off,
                receiveShadows = false,
            };
            Graphics.RenderMeshInstanced(rp, BulletMesh, 0, matrices, n);
        }
    }
}
