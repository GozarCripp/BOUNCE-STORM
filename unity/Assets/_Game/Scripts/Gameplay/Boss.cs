using System;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // The stage boss, ported 1:1 from the browser version: a girl in an inflatable
    // battle-ring. Runs in browser units (game pixels, 60 fps frames) like Enemy.
    //
    //   Arrives from above to y=150, then sways side to side (x = centre +/- 125 px).
    //   Health = (Easy 0.7 : 1) * (900 + 400 * (stage-1)). Shots pass through for her
    //   first 90 frames. Phases change at 66% and 33% health: bullets clear, she
    //   taunts and pauses 70 frames, then fires the next pattern.
    //   Pattern for a phase = (phase + stage - 1) % 3, so each stage starts differently.
    //   Hits make her pop 3% bigger but don't flash her white (the prefab leaves
    //   ShotTarget.FlashRenderers empty): the player's stream hits her ~12 times a
    //   second, so a flash would keep her white for most of the fight.
    //   Defeat: she shakes until the slow-mo replay ends (ReplayDirector calls Leave), or 110 frames without one,
    //   then leaves and the stage is cleared.
    [RequireComponent(typeof(ShotTarget))]
    public class Boss : MonoBehaviour
    {
        public struct Profile
        {
            public string Name;
            public Color Skin, Hair, Outfit, Ring;
        }

        // Browser BOSSES table: one per stage, looping.
        public static readonly Profile[] Profiles =
        {
            new Profile { Name = "ADMIRAL AQUA-ZETA",   Skin = Hex("#f0c3a0"), Hair = Hex("#f2e3a6"), Outfit = Hex("#ff2d95"), Ring = Hex("#ff7ac8") },
            new Profile { Name = "CAPTAIN COCO-BOMBA",  Skin = Hex("#b97a52"), Hair = Hex("#1c1420"), Outfit = Hex("#7cff4f"), Ring = Hex("#ffe14d") },
            new Profile { Name = "LADY LIFEGUARD 9000", Skin = Hex("#e8b490"), Hair = Hex("#b5421f"), Outfit = Hex("#ffe14d"), Ring = Hex("#52f2ff") },
        };

        // Placeholder lines until the taunt-writing item (homages, no exact quotes).
        public static readonly string[] Taunts =
            { "Jiggle THIS!", "Bounce harder!", "Nice spike, shortcake~", "Is that all you got?", "My turn to serve!" };

        public const float BulletHeight = 3.2f;
        public const float ModelHeight = 0.5f;      // the ring floats on the water
        const float MuzzleOffsetPx = 30f;           // browser: bullets and model sit 30 px below her centre

        [Header("Parts (tinted per boss)")]
        public Renderer[] SkinRenderers, HairRenderers, OutfitRenderers, RingRenderers;
        [Tooltip("Turret heads that turn to face the player.")]
        public Transform[] Turrets;
        [Tooltip("Bounces when she fires or is hurt.")]
        public Transform Rider;

        // One model per boss, in Profiles order; Launch shows the stage's one and takes its turrets and rider.
        [Serializable] public struct Model { public GameObject Root; public Transform[] Turrets; public Transform Rider; }
        public Model[] Models;

        public event Action<Boss> Defeated;          // the moment her health runs out
        public event Action<Boss> Finished;          // after the defeat sequence; she is gone
        public event Action<Boss, string> Taunted;

        public ShotTarget Target { get; private set; }
        public Profile Current { get; private set; }
        public int Phase { get; private set; }
        public bool Dead { get; private set; }
        public string TauntText { get; private set; } = "";
        public float TauntFrames { get; private set; }  // > 0 while the bubble should show
        // Where the taunt bubble sits: 50 px above her centre, at head height (browser: pr(x, y-50, 9)).
        public Vector3 TauntAnchor => Playfield.EnemyToWorld(_x, _y - 50f, 9f);
        public float HealthFraction => Target.MaxHealth > 0f ? Mathf.Max(0f, Target.Health / Target.MaxHealth) : 0f;

        // Browser state
        float _x, _y, _t, _a, _c, _k, _ang, _pause, _flash, _deadT;
        int _stage;
        const int Lanes = 9;
        int _gap = 3, _gapDir = 1;     // Lady Lifeguard's open lanes
        // Rider bounce (stands in for the browser's jiggle rig until the real model)
        float _bounce, _bounceVel;
        Vector3 _riderBase;

        void Awake()
        {
            Target = GetComponent<ShotTarget>();
            Target.Damaged += (t, d) => { _flash = 2f; Kick(0.5f); if (d >= BigHit) Flinch(); };
            Target.Destroyed += t => Defeat();
            if (Rider != null) _riderBase = Rider.localPosition;
        }

        public void Launch(int stage, bool easy)
        {
            _stage = Mathf.Max(1, stage);
            int who = (_stage - 1) % Profiles.Length;
            Current = Profiles[who];
            if (Models != null && who < Models.Length && Models[who].Root != null)
            {
                for (int i = 0; i < Models.Length; i++)
                    if (Models[i].Root != null) Models[i].Root.SetActive(i == who);
                Turrets = Models[who].Turrets;
                Rider = Models[who].Rider;
                if (Rider != null) _riderBase = Rider.localPosition;
                _anim = Models[who].Root.GetComponentInChildren<Animator>();   // starts on her intro pose
            }
            Tint(SkinRenderers, Current.Skin);
            Tint(HairRenderers, Current.Hair);
            Tint(OutfitRenderers, Current.Outfit);
            Tint(RingRenderers, Current.Ring);

            Target.MaxHealth = (easy ? 0.7f : 1f) * (900f + 400f * (_stage - 1));
            Target.ResetHealth();
            Target.BoxHalfExtents = new Vector2(55f, 85f) * Playfield.UnitsPerGamePixel;
            Target.CentreOffsetZ = MuzzleOffsetPx * Playfield.UnitsPerGamePixel;  // her centre is 30 px above the model
            Target.Hittable = false;

            _x = Playfield.GameWidth / 2f; _y = -170f;
            _t = _a = _c = _k = _ang = _pause = _flash = _deadT = 0f;
            Phase = 0; Dead = false; TauntFrames = 0f; TauntText = "";
            gameObject.SetActive(true);
            Place();
        }

        void Update()
        {
            float dt = Time.deltaTime * Playfield.FrameRate;
            _t += dt; _flash -= dt; TauntFrames -= dt;

            if (Dead)
            {
                _deadT += dt;
                if (Mathf.Repeat(_deadT, 10f) < dt) Kick(6f);
                Animate(dt);
                if (_deadT >= 110f) Leave();
                return;
            }

            if (_t < 120f)
            {
                _y += (150f - _y) * (1f - Mathf.Pow(1f - 0.04f, dt));
                _x = Playfield.GameWidth / 2f;
            }
            else
            {
                _x = Playfield.GameWidth / 2f + Mathf.Sin((_t - 120f) * 0.011f) * 125f;
                _y = 150f + Mathf.Sin((_t - 120f) * 0.025f) * 16f;
            }
            Target.Hittable = _t > 90f;

            float hp = Target.Health, max = Target.MaxHealth;
            int ph = hp > max * 0.66f ? 0 : hp > max * 0.33f ? 1 : 2;
            if (ph != Phase)
            {
                Phase = ph;
                _pause = 70f;
                TauntText = Taunts[UnityEngine.Random.Range(0, Taunts.Length)];
                TauntFrames = 110f;
                EnemyBullets.Instance?.ClearAll(scored: true);
                Kick(8f);
                Flinch();
                Taunted?.Invoke(this, TauntText);
            }

            _pause -= dt;
            Place();
            if (_t > 110f && _pause <= 0f)
            {
                FirePattern(PatternFor(ph, _stage), dt);
                _k += dt;
                if (_k >= 30f) { _k = 0f; Kick(3f); }
            }
            Animate(dt);
        }

        // ---- patterns (browser PAT table) --------------------------------------
        // Browser angles have y pointing down the screen; Unity's Z points up it,
        // so a browser angle a becomes -a here. Aimed shots use world positions directly.
        // Which pattern a phase uses. Bosses 2 and 3 end on their own signature pattern (3 and 4);
        // everything else is the browser's rotation, so each stage starts differently.
        public static int PatternFor(int phase, int stage)
        {
            int boss = (Mathf.Max(1, stage) - 1) % Profiles.Length;
            return phase == 2 && boss > 0 ? 2 + boss : (phase + Mathf.Max(1, stage) - 1) % 3;
        }

        void FirePattern(int index, float dt)
        {
            float D = Difficulty.Current.FireRate;
            switch (index)
            {
                case 0:   // aimed 7-way fan + slow rotating ring
                    _a += dt;
                    if (_a >= 45f / D)
                    {
                        _a = 0f;
                        float aim = AimFromMuzzle();
                        for (int i = -3; i <= 3; i++) Shoot(aim + i * 0.16f, 3.2f, 0);
                    }
                    _c += dt;
                    if (_c >= 100f)
                    {
                        _c = 0f;
                        int n = Mathf.RoundToInt(24f * D);
                        for (int i = 0; i < n; i++) Shoot(-(i / (float)n * 2f * Mathf.PI + _t * 0.01f), 2f, 1);
                    }
                    break;

                case 1:   // three-armed spiral
                    _a += dt;
                    while (_a >= 4f / D)
                    {
                        _a -= 4f / D;
                        _ang += 0.31f;
                        for (int k = 0; k < 3; k++) Shoot(-(_ang + k * 2.094f), 2.6f, k % 2 == 1 ? 0 : 2);
                    }
                    break;

                case 2:   // sweeping 5-way spray + aimed burst ring
                    _a += dt;
                    if (_a >= 6f / D)
                    {
                        _a = 0f;
                        float s = Mathf.PI / 2f + Mathf.Sin(_t * 0.04f);
                        for (int i = -2; i <= 2; i++) Shoot(-(s + i * 0.12f), 3.4f, 1);
                    }
                    _c += dt;
                    if (_c >= 110f)
                    {
                        _c = 0f;
                        int n = Mathf.RoundToInt(14f * D);
                        float aim = AimFrom(Playfield.EnemyToWorld(_x, _y, BulletHeight));   // browser aims from her centre
                        for (int i = 0; i < n; i++) Shoot(aim + i / (float)n * 2f * Mathf.PI, 3.8f, 2);
                    }
                    break;

                case 3:   // Coco-Bomba, coconut cannon: three slow heavy clusters lobbed at her + a two-speed blast ring
                    _a += dt;
                    if (_a >= 64f / D)
                    {
                        _a = 0f;
                        float aim = AimFromMuzzle();
                        for (int i = -1; i <= 1; i++) Coconut(aim + i * 0.42f, 2.1f);
                    }
                    _c += dt;
                    if (_c >= 150f)
                    {
                        _c = 0f;
                        int n = Mathf.RoundToInt(16f * D);
                        for (int i = 0; i < n; i++)
                        {
                            float ring = i / (float)n * 2f * Mathf.PI + _t * 0.013f;
                            Shoot(-ring, 1.7f, 1);
                            Shoot(-(ring + Mathf.PI / n), 2.5f, 1);
                        }
                    }
                    break;

                case 4:   // Lady Lifeguard 9000, lane ropes: walls of bullets with a two-lane gap that walks one lane a volley + a whistle burst
                    _a += dt;
                    if (_a >= 30f / D)
                    {
                        _a = 0f;
                        _gap = Mathf.Clamp(_gap + _gapDir, 0, Lanes - 2);
                        if (_gap == 0 || _gap == Lanes - 2) _gapDir = -_gapDir;
                        for (int i = 0; i < Lanes; i++)
                        {
                            if (i == _gap || i == _gap + 1) continue;
                            float x = (i + 0.5f) / Lanes * Playfield.GameWidth;
                            EnemyBullets.Instance?.Spawn(Playfield.EnemyToWorld(x, _y + MuzzleOffsetPx, BulletHeight),
                                                         -Mathf.PI / 2f, Playfield.Speed(2.4f), 2);
                        }
                    }
                    _c += dt;
                    if (_c >= 130f)
                    {
                        _c = 0f;
                        float aim = AimFromMuzzle();
                        for (int i = 0; i < 3; i++) Shoot(aim, 3f + i * 0.45f, 0);
                    }
                    break;
            }
        }

        Vector3 Muzzle => Playfield.EnemyToWorld(_x, _y + MuzzleOffsetPx, BulletHeight);

        float AimFromMuzzle() => AimFrom(Muzzle);

        static float AimFrom(Vector3 from)
        {
            var hb = PlayerHitbox.Instance;
            return hb != null ? EnemyBullets.AimAngle(from, hb.transform.position) : -Mathf.PI / 2f;
        }

        void Shoot(float angle, float speedPxPerFrame, int kind) =>
            EnemyBullets.Instance?.Spawn(Muzzle, angle, Playfield.Speed(speedPxPerFrame), kind);

        // One "coconut": a bullet with six more packed around it, all flying the same way.
        void Coconut(float angle, float speedPxPerFrame)
        {
            var bullets = EnemyBullets.Instance;
            if (bullets == null) return;
            float speed = Playfield.Speed(speedPxPerFrame), r = bullets.GlowRadius * 1.15f;
            bullets.Spawn(Muzzle, angle, speed, 1);
            for (int i = 0; i < 6; i++)
            {
                float a = i * Mathf.PI / 3f;
                bullets.Spawn(Muzzle + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r, angle, speed, 0);
            }
        }

        // ---- defeat --------------------------------------------------------------
        void Defeat()
        {
            if (Dead) return;
            Dead = true;
            Target.Hittable = false;
            TauntFrames = 0f;
            Kick(10f);
            if (_anim != null) _anim.SetTrigger(DefeatId);
            Defeated?.Invoke(this);
        }

        public void Leave()
        {
            if (!gameObject.activeSelf) return;
            gameObject.SetActive(false);
            Finished?.Invoke(this);
        }

        // ---- presentation ----------------------------------------------------------
        void Place() => transform.position = Playfield.EnemyToWorld(_x, _y + MuzzleOffsetPx, ModelHeight);

        void Kick(float m) => _bounceVel += m * 0.6f;

        // Her hit clip: on a phase change and on a bomb-sized hit, not on every shot (about 12 a second).
        const float BigHit = 20f;
        static readonly int HitId = Animator.StringToHash("Hit"), DefeatId = Animator.StringToHash("Defeat");
        Animator _anim;
        void Flinch() { if (_anim != null && !Dead) _anim.SetTrigger(HitId); }

        void Animate(float dt)
        {
            // Springy bounce of the rider (placeholder for the jiggle rig).
            float step = dt / Playfield.FrameRate;
            _bounceVel += (-120f * _bounce - 9f * _bounceVel) * step;
            _bounce = Mathf.Clamp(_bounce + _bounceVel * step, -1.2f, 1.2f);
            if (Rider != null) Rider.localPosition = _riderBase + Vector3.up * _bounce;

            transform.localScale = Vector3.one * (_flash > 0f ? 1.03f : 1f);

            var hb = PlayerHitbox.Instance;
            if (hb != null && Turrets != null)
                foreach (var t in Turrets)
                {
                    if (t == null) continue;
                    Vector3 d = hb.transform.position - t.position; d.y = 0f;
                    if (d.sqrMagnitude > 1e-4f) t.rotation = Quaternion.LookRotation(d, Vector3.up);
                }
        }

        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");

        void Tint(Renderer[] renderers, Color c)
        {
            if (renderers == null) return;
            foreach (var r in renderers)
                if (r != null) r.material.SetColor(BaseColorId, c);   // per-boss instance; the hit flash uses a property block on top
        }

        static Color Hex(string h) => ColorUtility.TryParseHtmlString(h, out var c) ? c : Color.magenta;
    }
}
