using System;
using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Anything the player's shots can hit: enemies and the boss.
    // A shot hits when it comes within Radius + ShotRadius on the playfield
    // plane (browser: enemy radius + 6 px). Each hit flashes the target white.
    public class ShotTarget : MonoBehaviour
    {
        static readonly List<ShotTarget> _all = new List<ShotTarget>();
        public static IReadOnlyList<ShotTarget> All => _all;

        public const float ShotRadius = 0.6f;

        [Tooltip("Hit radius in world units (browser: saucer 15 px = 1.5, flamingo 2.6, turret 2.4).")]
        public float Radius = 1.5f;
        [Tooltip("If set, a box (half width X, half depth Z) instead of a circle. Browser boss: 55 x 85 px.")]
        public Vector2 BoxHalfExtents;
        [Tooltip("Shifts the hit area up (+) or down (-) the screen from the transform.")]
        public float CentreOffsetZ;
        [Tooltip("Off: shots fly straight through (boss while arriving).")]
        public bool Hittable = true;
        public float MaxHealth = 3f;
        public float Health { get; private set; }

        [Header("Hit flash")]
        public Renderer[] FlashRenderers;
        public float FlashTime = 0.05f;   // browser: 2 frames

        public event Action<ShotTarget, float> Damaged;   // target, damage
        public event Action<ShotTarget> Destroyed;
        public static event Action<ShotTarget> AnyDamaged;   // every target: sound hooks in here

        float _flash;
        MaterialPropertyBlock _mpb;
        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");

        void OnEnable()
        {
            Health = MaxHealth;
            _all.Add(this);
        }

        void OnDisable()
        {
            _all.Remove(this);
            SetFlash(false);
        }

        public bool Contains(Vector3 shotPos)
        {
            if (!Hittable) return false;
            Vector3 p = transform.position;
            float dx = shotPos.x - p.x, dz = shotPos.z - (p.z + CentreOffsetZ);
            if (BoxHalfExtents != Vector2.zero)
                return Mathf.Abs(dx) < BoxHalfExtents.x && Mathf.Abs(dz) < BoxHalfExtents.y;
            float r = Radius + ShotRadius;
            return dx * dx + dz * dz < r * r;
        }

        public void TakeDamage(float damage)
        {
            if (Health <= 0f) return;
            Health -= damage;
            _flash = FlashTime;
            SetFlash(true);
            Damaged?.Invoke(this, damage);
            AnyDamaged?.Invoke(this);
            if (Health <= 0f)
                Destroyed?.Invoke(this);
        }

        public void ResetHealth() => Health = MaxHealth;

        void Update()
        {
            if (_flash > 0f && (_flash -= Time.deltaTime) <= 0f)
                SetFlash(false);
        }

        void SetFlash(bool on)
        {
            if (FlashRenderers == null) return;
            _mpb ??= new MaterialPropertyBlock();
            foreach (var r in FlashRenderers)
            {
                if (r == null) continue;
                if (on)
                {
                    r.GetPropertyBlock(_mpb);
                    _mpb.SetColor(BaseColorId, BounceStorm.Art.Palette.HitFlash);
                    r.SetPropertyBlock(_mpb);
                }
                else
                {
                    r.SetPropertyBlock(null);
                }
            }
        }
    }
}
