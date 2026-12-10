using System;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // The player's tiny hitbox: only bullets that reach this dot hurt her, so
    // her body can brush past bullets (that's a graze, worth points later).
    // Browser values: hitbox 2.5 px (Easy 3 px) + bullet 3.5 px, graze 20 px.
    // A hit clears every enemy bullet; GameSession takes the life and runs the death.
    public class PlayerHitbox : MonoBehaviour
    {
        public static PlayerHitbox Instance { get; private set; }

        public PlayerController Player;

        [Header("Sizes (world units)")]
        public float HitRadius = 0.25f;     // Easy mode: 0.3
        public float BulletRadius = 0.35f;
        public float GrazeRadius = 2f;

        [Header("Invulnerability (browser: 120 frames at start, 180 after a hit)")]
        public float StartInvulnerability = 2f;
        public float HitInvulnerability = 3f;
        public float BlinkInterval = 0.08f;

        [Header("Visuals")]
        [Tooltip("Renderers that blink while she can't be hit.")]
        public Renderer[] BlinkRenderers;
        [Tooltip("The visible hitbox dot; grows a little in focus mode.")]
        public Transform Dot;
        public float DotScale = 1f;
        public float DotFocusScale = 1.3f;

        public float Invulnerable { get; private set; }
        // How fast she's moving (world units per second, smoothed over a few frames),
        // from her position whatever moves her: drag, keys or a test. Enemies lead with it.
        public Vector3 Velocity { get; private set; }
        Vector3 _lastPos;
        bool _hasLastPos;
        public bool CanBeHit => Invulnerable <= 0f && isActiveAndEnabled;

        public event Action Hit;

        void OnEnable()
        {
            Instance = this;
            if (Player == null) Player = GetComponent<PlayerController>();
            Invulnerable = StartInvulnerability;
            _blink = true;
            Velocity = Vector3.zero;
            _hasLastPos = false;      // a respawn moves her: not a dash
        }

        bool _blink;

        // Safe time. blink: flash her like after a hit (bomb, respawn); off for the
        // quiet safety after a boss kill. Never shortens time she already has.
        public void Protect(float seconds, bool blink = false)
        {
            if (seconds <= Invulnerable) return;
            Invulnerable = seconds;
            _blink = blink;
            if (!blink) SetVisible(true);
        }

        // Instance stays set while she's down, so enemies keep aiming at her (browser);
        // CanBeHit is false while this is disabled.
        void OnDisable() => SetVisible(true);

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        public void TakeHit()
        {
            if (!CanBeHit) return;
            Invulnerable = HitInvulnerability;
            _blink = true;
            EnemyBullets.Instance?.ClearAll();
            Hit?.Invoke();
        }

        void Update()
        {
            float dt = Time.deltaTime;
            Vector3 pos = transform.position;
            if (_hasLastPos && dt > 0f)
                Velocity = Vector3.Lerp(Velocity, (pos - _lastPos) / dt, 1f - Mathf.Exp(-dt * 20f));
            _lastPos = pos; _hasLastPos = true;

            if (Invulnerable > 0f)
            {
                Invulnerable = Mathf.Max(0f, Invulnerable - Time.deltaTime);
                SetVisible(!_blink || Invulnerable <= 0f || Mathf.FloorToInt(Invulnerable / BlinkInterval) % 2 == 0);
            }

            if (Dot != null)
            {
                float s = Player != null && Player.Focus ? DotFocusScale : DotScale;
                Dot.localScale = Vector3.one * s;
            }
        }

        void SetVisible(bool visible)
        {
            if (BlinkRenderers == null) return;
            foreach (var r in BlinkRenderers)
                if (r != null) r.enabled = visible;
        }
    }
}
