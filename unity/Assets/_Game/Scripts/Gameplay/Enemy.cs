using System;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    public enum EnemyType { Saucer = 0, Flamingo = 1, BeachBallTurret = 2 }

    // One enemy, ported 1:1 from the browser version. Movement and firing run in
    // browser units (game pixels, 60 fps frames) and are mapped to the world each
    // frame, so the numbers below can be checked against index.html directly.
    //
    //   Saucer:    3 HP, radius 15 px, 100 pts. Drifts down 2.1 px/frame, sways sideways,
    //              fires 1 aimed bullet every 90 frames while on the playfield.
    //   (Balance pass: aimed shots lead her a little, and fire speeds up as a stage heats
    //    up; see Difficulty.)
    //   Flamingo:  18 HP, radius 26 px, 450 pts. Floats down (fast, then slow), sways,
    //              fires 5 aimed bullets 0.2 rad apart every 100 frames.
    //   Turret:    30 HP, radius 24 px, 700 pts. Glides to y=130, spins out 2 bullets every
    //              7 frames for 420 frames, then leaves upwards.
    [RequireComponent(typeof(ShotTarget))]
    public class Enemy : MonoBehaviour
    {
        public struct Stats { public float Hp, Radius, Score; }
        public static readonly Stats[] TypeStats =
        {
            new Stats { Hp = 3f, Radius = 15f, Score = 100f },
            new Stats { Hp = 18f, Radius = 26f, Score = 450f },
            new Stats { Hp = 30f, Radius = 24f, Score = 700f },
        };

        public const float Height = 3.2f;   // flies 3.2 units above the water, like the bullets

        public EnemyType Type;
        [Tooltip("Spins (saucer rotor, beach ball). Optional.")]
        public Transform Spinner;

        public static event Action<Enemy> Killed;   // score, chain and effects hook in here

        public ShotTarget Target { get; private set; }
        public bool Alive { get; private set; }
        public float ScoreValue => TypeStats[(int)Type].Score;

        // Browser state
        float _x, _y, _x0, _t, _f, _a, _amp, _ph, _flash;
        Action<Enemy> _release;

        void Awake()
        {
            Target = GetComponent<ShotTarget>();
            Target.Destroyed += OnDestroyedByShots;
            Target.Damaged += (t, d) => _flash = 2f;
        }

        // x, y in browser game pixels (0..480, 0..720; negative y is above the playfield).
        public void Launch(float x, float y, float amp, Action<Enemy> release)
        {
            var s = TypeStats[(int)Type];
            Target.MaxHealth = s.Hp;
            Target.Radius = s.Radius * Playfield.UnitsPerGamePixel;
            Target.ResetHealth();
            _x = _x0 = x;
            _y = y;
            _amp = amp;
            _t = 0f;
            _f = UnityEngine.Random.value * 40f;
            _a = 0f;
            _ph = UnityEngine.Random.value * 6f;
            _flash = 0f;
            _release = release;
            Alive = true;
            gameObject.SetActive(true);
            transform.localScale = Vector3.one;
            PlaceInWorld();
        }

        void Update()
        {
            if (!Alive) return;
            float dt = Time.deltaTime * Playfield.FrameRate;   // browser frames
            var d = Difficulty.Current;
            _t += dt; _f += dt; _flash -= dt;

            switch (Type)
            {
                case EnemyType.Saucer:
                    _y += 2.1f * dt;
                    _x = _x0 + Mathf.Sin(_t * 0.05f + _ph) * _amp;
                    if (_f >= 90f / d.FireRateNow && _y > 0f && _y < 500f) { _f = 0f; Fire(1, 0f, 3.2f, 0); }
                    break;
                case EnemyType.Flamingo:
                    _y += (_y < 200f ? 1.3f : 0.6f) * dt;
                    _x = _x0 + Mathf.Sin(_t * 0.03f) * 50f;
                    if (_f >= 100f / d.FireRateNow && _y > 0f) { _f = 0f; Fire(5, 0.2f, 2.8f, 1); }
                    break;
                case EnemyType.BeachBallTurret:
                    if (_t < 420f) _y += (130f - _y) * (1f - Mathf.Pow(1f - 0.04f, dt));
                    else _y -= 2f * dt;
                    while (_f >= 7f / d.FireRateNow && _y > 0f)
                    {
                        _f -= 7f / d.FireRateNow;
                        _a += 0.33f;
                        Spin(-_a, 2.4f, 2);              // browser angles point down the screen; Unity's Z points up
                        Spin(-_a - Mathf.PI, 2.4f, 2);
                    }
                    break;
            }

            PlaceInWorld();
            Animate(dt);

            // Touching her body hurts too (browser: within 70% of the enemy radius).
            var hb = PlayerHitbox.Instance;
            if (hb != null && hb.CanBeHit)
            {
                Vector3 p = hb.transform.position, e = transform.position;
                float r = Target.Radius * 0.7f;
                if ((p.x - e.x) * (p.x - e.x) + (p.z - e.z) * (p.z - e.z) < r * r)
                    hb.TakeHit();
            }

            // Leave once off the bottom, or once a turret has flown back up past the top.
            // (Browser: H + 40; a 9:16 screen shows a little more at the bottom, so wait longer.)
            if (_y > Playfield.GameHeight + 130f || (_y < -60f && _t > 30f))
                Release();
        }

        // Aimed shots: n bullets centred on the player, `step` radians apart. Half the volleys
        // aim part of the way to where she's heading (Difficulty.LeadShare), the rest straight
        // at her, so neither a steady drift nor a quick turn back is always safe.
        void Fire(int n, float step, float speedPxPerFrame, int kind)
        {
            var bullets = EnemyBullets.Instance;
            var hb = PlayerHitbox.Instance;
            if (bullets == null) return;
            Vector3 from = transform.position;
            float speed = Playfield.Speed(speedPxPerFrame);
            float aim = hb != null
                ? EnemyBullets.AimAngle(from, LeadTarget(from, hb, speed * bullets.SpeedScale, UnityEngine.Random.value < 0.5f ? Difficulty.Current.LeadShare : 0f))
                : -Mathf.PI / 2f;
            int half = n / 2;
            for (int i = -half; i <= half; i++)
                bullets.Spawn(from, aim + i * step, speed, kind);
        }

        // Where she'll be when a bullet fired now reaches her, `share` of the way (0 = where she is).
        public static Vector3 LeadTarget(Vector3 from, PlayerHitbox hb, float bulletSpeed, float share)
        {
            Vector3 her = hb.transform.position;
            if (share <= 0f || bulletSpeed <= 0f) return her;
            float flight = new Vector2(her.x - from.x, her.z - from.z).magnitude / bulletSpeed;
            Vector3 v = hb.Velocity;
            return her + new Vector3(v.x, 0f, v.z) * (flight * share);
        }

        void Spin(float angle, float speedPxPerFrame, int kind) =>
            EnemyBullets.Instance?.Spawn(transform.position, angle, Playfield.Speed(speedPxPerFrame), kind);

        void PlaceInWorld() => transform.position = Playfield.EnemyToWorld(_x, _y, Height);

        void Animate(float dt)
        {
            if (Spinner != null)
            {
                if (Type == EnemyType.Saucer) Spinner.localRotation = Quaternion.Euler(0f, _t * 0.4f * Mathf.Rad2Deg, 0f);
                else if (Type == EnemyType.BeachBallTurret) Spinner.localRotation = Quaternion.Euler(_t * 0.03f * Mathf.Rad2Deg, _t * 0.05f * Mathf.Rad2Deg, 0f);
            }
            transform.localScale = Vector3.one * (_flash > 0f ? 1.15f : 1f);   // pops a little when hit
        }

        void OnDestroyedByShots(ShotTarget t)
        {
            if (!Alive) return;
            Killed?.Invoke(this);
            Release();
        }

        // Removes the enemy without scoring (bomb clears, boss kills, leaving the screen).
        public void Release()
        {
            if (!Alive) return;
            Alive = false;
            gameObject.SetActive(false);
            _release?.Invoke(this);
        }
    }
}
