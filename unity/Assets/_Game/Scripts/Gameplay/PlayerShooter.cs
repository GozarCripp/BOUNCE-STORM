using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // One live player shot; ShotTarget takes its damage when it hits.
    public class PlayerShot
    {
        public Transform Transform;
        public ShotKind Kind;
        public Vector3 Velocity;
        public Vector3 PathPos;      // wave shots weave around this line
        public float Damage;
        public float Age;
        public float Phase;
    }

    // Auto-fire: while the player is alive she always shoots, like the design asks.
    // One volley every 5 frames (12 per second), as in the browser version. What a volley
    // holds comes from her power level (PlayerPower, 1 to 10) through ShotLevels:
    //  - Spread (normal): level 1 is the browser's 3-way fan; it grows to a 13-way fan with
    //    side lasers, waves, seekers and, at 10, a spiral storm all around her.
    //  - Focus (Shift):   parallel lanes, 2 at level 1 (the browser's focus) to 6.
    public class PlayerShooter : MonoBehaviour
    {
        public PlayerController Player;
        [Tooltip("Straight shot template (deactivated copies are pooled).")]
        public GameObject ShotTemplate;
        [Tooltip("Templates for Wave, Seek and Spiral shots; empty falls back to ShotTemplate.")]
        public GameObject[] KindTemplates = new GameObject[3];

        [Header("Rate")]
        public float ShotsPerSecond = Playfield.FrameRate / 5f;   // 12 volleys/s
        [Tooltip("Spawn ahead of the ship (browser: 30 game px).")]
        public float MuzzleOffset = 3f;
        public float ShotHeight = 2f;

        [Header("Shot kinds")]
        public float WaveAmplitude = 3.2f;       // units either side
        public float WaveFrequency = 7f;         // radians per second
        public float SeekTurnRate = 5f;          // radians per second
        public float SeekTime = 1.6f;            // seconds before a seeker flies straight
        public int MaxShots = 800;

        [Tooltip("0 = follow PlayerPower; 1-10 forces a level (testing).")]
        public int LevelOverride;

        public bool Firing = true;
        public int ActiveCount => _active.Count;
        public int Level => LevelOverride > 0 ? LevelOverride
            : PlayerPower.Instance != null ? PlayerPower.Instance.Level : 1;

        readonly List<PlayerShot> _active = new List<PlayerShot>();
        readonly Stack<PlayerShot>[] _pools = { new Stack<PlayerShot>(), new Stack<PlayerShot>(), new Stack<PlayerShot>(), new Stack<PlayerShot>() };
        readonly Quaternion[] _tilts = new Quaternion[4];
        float _cooldown;
        int _volley;
        Transform _container;

        void Awake()
        {
            if (Player == null) Player = GetComponent<PlayerController>();
            _container = new GameObject("Player Shots").transform;
            for (int k = 0; k < 4; k++)
            {
                var t = Template((ShotKind)k);
                // Templates lie along +Z; keep that tilt when aiming each shot.
                _tilts[k] = t != null ? t.transform.localRotation : Quaternion.identity;
            }
            if (ShotTemplate != null) ShotTemplate.SetActive(false);
            foreach (var t in KindTemplates) if (t != null) t.SetActive(false);
        }

        GameObject Template(ShotKind kind)
        {
            int i = (int)kind - 1;
            if (i >= 0 && KindTemplates != null && i < KindTemplates.Length && KindTemplates[i] != null)
                return KindTemplates[i];
            return ShotTemplate;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            MoveShots(dt);

            if (!Firing || ShotTemplate == null)
            {
                _cooldown = 0f;
                return;
            }
            _cooldown -= dt;
            if (_cooldown > 0f) return;
            _cooldown += 1f / ShotsPerSecond;
            if (_cooldown < 0f) _cooldown = 0f;   // don't burst after a hitch
            FireVolley(Player != null && Player.Focus);
        }

        public void FireVolley(bool focus)
        {
            Vector3 muzzle = transform.position + new Vector3(0f, ShotHeight, MuzzleOffset);
            var guns = focus ? ShotLevels.Focus(Level) : ShotLevels.Spread(Level);
            foreach (var g in guns)
            {
                if (_volley % g.Every != 0) continue;
                float a = g.Angle + g.Spin * _volley;
                var vel = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * g.Speed;
                Spawn(g.Kind, muzzle + Vector3.right * g.OffsetX, vel, g.Damage, g.Phase);
            }
            _volley++;
        }

        void Spawn(ShotKind kind, Vector3 pos, Vector3 velocity, float damage, float phase)
        {
            if (_active.Count >= MaxShots) return;
            var pool = _pools[(int)kind];
            PlayerShot shot = pool.Count > 0
                ? pool.Pop()
                : new PlayerShot { Kind = kind, Transform = Instantiate(Template(kind), _container).transform };
            shot.Velocity = velocity;
            shot.PathPos = pos;
            shot.Damage = damage;
            shot.Age = 0f;
            shot.Phase = phase;
            shot.Transform.SetPositionAndRotation(pos, Quaternion.LookRotation(velocity) * _tilts[(int)kind]);
            shot.Transform.gameObject.SetActive(true);
            _active.Add(shot);
        }

        void MoveShots(float dt)
        {
            var cam = Playfield.ViewCamera;
            for (int i = _active.Count - 1; i >= 0; i--)
            {
                PlayerShot s = _active[i];
                s.Age += dt;
                if (s.Kind == ShotKind.Seek && s.Age < SeekTime) Steer(s, dt);
                s.PathPos += s.Velocity * dt;
                Vector3 pos = s.PathPos;
                if (s.Kind == ShotKind.Wave)
                {
                    // Weave sideways across the flight line; the swing grows in over 0.15 s.
                    Vector3 side = new Vector3(s.Velocity.z, 0f, -s.Velocity.x).normalized;
                    float grow = Mathf.Min(1f, s.Age / 0.15f);
                    pos += side * (Mathf.Sin(s.Age * WaveFrequency + s.Phase) * WaveAmplitude * grow);
                }
                s.Transform.position = pos;
                if (s.Kind == ShotKind.Seek)
                    s.Transform.rotation = Quaternion.LookRotation(s.Velocity) * _tilts[(int)s.Kind];
                if (IsGone(cam, pos) || HitTarget(s))
                    Recycle(i);
            }
        }

        // Turn towards the nearest live target ahead of the shot.
        void Steer(PlayerShot s, float dt)
        {
            var targets = ShotTarget.All;
            Vector3 p = s.PathPos;
            ShotTarget best = null;
            float bestD = float.MaxValue;
            for (int j = 0; j < targets.Count; j++)
            {
                var t = targets[j];
                if (t.Health <= 0f || !t.Hittable) continue;
                Vector3 d = t.transform.position - p;
                if (d.z < -2f) continue;
                float d2 = d.x * d.x + d.z * d.z;
                if (d2 < bestD) { bestD = d2; best = t; }
            }
            if (best == null) return;
            Vector3 to = best.transform.position - p; to.y = 0f;
            s.Velocity = Vector3.RotateTowards(s.Velocity, to.normalized * s.Velocity.magnitude, SeekTurnRate * dt, 0f);
        }

        // A shot stops at the first target it touches and deals its damage.
        static bool HitTarget(PlayerShot s)
        {
            var targets = ShotTarget.All;
            Vector3 pos = s.Transform.position;
            for (int j = targets.Count - 1; j >= 0; j--)
            {
                var t = targets[j];
                if (t.Health <= 0f || !t.Contains(pos)) continue;
                t.TakeDamage(s.Damage);   // may destroy the target; stop looking now
                return true;
            }
            return false;
        }

        // Returns a shot to the pool.
        public void Recycle(int index)
        {
            PlayerShot s = _active[index];
            s.Transform.gameObject.SetActive(false);
            _active.RemoveAt(index);
            _pools[(int)s.Kind].Push(s);
        }

        // A shot is finished once it has flown off the screen, or so far
        // away that the fog has swallowed it (the top of a tall phone shows sky).
        // While she's down (not firing) the screen edge doesn't count, so her last volley
        // flies on into the horizon in the death replay.
        bool IsGone(Camera cam, Vector3 pos)
        {
            if (pos.z > Playfield.ShotMaxZ || pos.z < Playfield.PlayerMinZ - 30f) return true;
            if (cam == null || !Firing) return false;
            Vector3 vp = cam.WorldToViewportPoint(pos);
            return vp.y > 1.02f || vp.y < -0.05f || vp.x < -0.05f || vp.x > 1.05f || vp.z <= 0f;
        }

        void OnDestroy()
        {
            if (_container != null) Destroy(_container.gameObject);
        }
    }
}
