using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Auto-fire: while the player is alive she always shoots, like the design asks.
    // For now a single straight stream at the browser's rate (one volley every
    // 5 frames = 12 per second). Spread and focus patterns are the next TODO item.
    public class PlayerShooter : MonoBehaviour
    {
        public PlayerController Player;
        [Tooltip("Shot prefab or template object (deactivated copies are pooled).")]
        public GameObject ShotTemplate;

        [Header("Browser values")]
        public float ShotsPerSecond = Playfield.FrameRate / 5f;   // 12
        public float ShotSpeed = Playfield.Speed(15f);            // 90 units/s
        [Tooltip("Spawn ahead of the ship (browser: 30 game px).")]
        public float MuzzleOffset = 3f;
        public float ShotHeight = 2f;

        public bool Firing = true;
        public int ActiveShots => _active.Count;
        public int ShotsFired { get; private set; }

        readonly List<Transform> _active = new List<Transform>();
        readonly Stack<Transform> _pool = new Stack<Transform>();
        float _cooldown;
        Transform _container;

        void Awake()
        {
            if (Player == null) Player = GetComponent<PlayerController>();
            _container = new GameObject("Player Shots").transform;
            if (ShotTemplate != null) ShotTemplate.SetActive(false);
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
            Spawn(transform.position + new Vector3(0f, ShotHeight, MuzzleOffset));
        }

        void Spawn(Vector3 pos)
        {
            Transform shot = _pool.Count > 0 ? _pool.Pop() : Instantiate(ShotTemplate, _container).transform;
            shot.position = pos;
            shot.gameObject.SetActive(true);
            _active.Add(shot);
            ShotsFired++;
        }

        void MoveShots(float dt)
        {
            Vector3 step = new Vector3(0f, 0f, ShotSpeed * dt);
            var cam = Camera.main;
            for (int i = _active.Count - 1; i >= 0; i--)
            {
                Transform s = _active[i];
                s.position += step;
                if (IsGone(cam, s.position))
                {
                    s.gameObject.SetActive(false);
                    _active.RemoveAt(i);
                    _pool.Push(s);
                }
            }
        }

        // A shot is finished once it has flown off the top of the screen, or so far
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
