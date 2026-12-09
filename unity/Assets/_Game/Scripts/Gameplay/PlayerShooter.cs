using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // One live player shot. Damage is read by hit detection (next TODO items).
    public class PlayerShot
    {
        public Transform Transform;
        public Vector3 Velocity;
        public float Damage;
    }

    // Auto-fire: while the player is alive she always shoots, like the design asks.
    // One volley every 5 frames (12 per second), as in the browser version:
    //  - Spread (normal): 3 shots fanned at -0.16, 0, +0.16 rad, 15 px/frame, 1.2 damage each.
    //  - Focus (Shift):   2 parallel shots 12 px apart, 16 px/frame, 2 damage each.
    //    Narrower but harder hitting, for bosses.
    public class PlayerShooter : MonoBehaviour
    {
        public PlayerController Player;
        [Tooltip("Shot prefab or template object (deactivated copies are pooled).")]
        public GameObject ShotTemplate;

        [Header("Rate")]
        public float ShotsPerSecond = Playfield.FrameRate / 5f;   // 12 volleys/s
        [Tooltip("Spawn ahead of the ship (browser: 30 game px).")]
        public float MuzzleOffset = 3f;
        public float ShotHeight = 2f;

        [Header("Spread shot")]
        public float SpreadSpeed = Playfield.Speed(15f);          // 90 units/s
        [Tooltip("Fan angles in radians (browser: -0.16, 0, 0.16).")]
        public float[] SpreadAngles = { -0.16f, 0f, 0.16f };
        public float SpreadDamage = 1.2f;

        [Header("Focus shot")]
        public float FocusSpeed = Playfield.Speed(16f);           // 96 units/s
        [Tooltip("Sideways offset of each focus shot (browser: 6 game px).")]
        public float FocusOffset = 0.6f;
        public float FocusDamage = 2f;

        public bool Firing = true;
        public IReadOnlyList<PlayerShot> Shots => _active;
        public int ActiveShots => _active.Count;
        public int ShotsFired { get; private set; }

        readonly List<PlayerShot> _active = new List<PlayerShot>();
        readonly Stack<PlayerShot> _pool = new Stack<PlayerShot>();
        float _cooldown;
        Transform _container;
        Quaternion _templateTilt = Quaternion.identity;

        void Awake()
        {
            if (Player == null) Player = GetComponent<PlayerController>();
            _container = new GameObject("Player Shots").transform;
            if (ShotTemplate != null)
            {
                // The template lies along +Z; keep that tilt when aiming each shot.
                _templateTilt = ShotTemplate.transform.localRotation;
                ShotTemplate.SetActive(false);
            }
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
            if (focus)
            {
                Spawn(muzzle + Vector3.left * FocusOffset, Vector3.forward * FocusSpeed, FocusDamage);
                Spawn(muzzle + Vector3.right * FocusOffset, Vector3.forward * FocusSpeed, FocusDamage);
            }
            else
            {
                foreach (float a in SpreadAngles)
                    Spawn(muzzle, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * SpreadSpeed, SpreadDamage);
            }
        }

        void Spawn(Vector3 pos, Vector3 velocity, float damage)
        {
            PlayerShot shot = _pool.Count > 0
                ? _pool.Pop()
                : new PlayerShot { Transform = Instantiate(ShotTemplate, _container).transform };
            shot.Velocity = velocity;
            shot.Damage = damage;
            shot.Transform.SetPositionAndRotation(pos, Quaternion.LookRotation(velocity) * _templateTilt);
            shot.Transform.gameObject.SetActive(true);
            _active.Add(shot);
            ShotsFired++;
        }

        void MoveShots(float dt)
        {
            var cam = Playfield.ViewCamera;
            for (int i = _active.Count - 1; i >= 0; i--)
            {
                PlayerShot s = _active[i];
                s.Transform.position += s.Velocity * dt;
                if (IsGone(cam, s.Transform.position) || HitTarget(s))
                    Recycle(i);
            }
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
            _pool.Push(s);
        }

        // A shot is finished once it has flown off the screen, or so far
        // away that the fog has swallowed it (the top of a tall phone shows sky).
        static bool IsGone(Camera cam, Vector3 pos)
        {
            if (pos.z > Playfield.ShotMaxZ) return true;
            if (cam == null) return false;
            Vector3 vp = cam.WorldToViewportPoint(pos);
            return vp.y > 1.02f || vp.x < -0.05f || vp.x > 1.05f || vp.z <= 0f;
        }

        void OnDestroy()
        {
            if (_container != null) Destroy(_container.gameObject);
        }
    }
}
