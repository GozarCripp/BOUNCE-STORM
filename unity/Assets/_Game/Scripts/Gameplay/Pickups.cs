using System;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace BounceStorm.Gameplay
{
    public enum PickupKind { Power = 0, Gem = 1, Bomb = 2 }

    // Items enemies drop (David: power, point gems and bombs):
    //   P (power)  raises her shot level (PlayerPower); at max level it pays MaxPowerPoints.
    //   Gem        GemPoints x the chain multiplier.
    //   Bomb       +1 bomb (5 at most; a full stock pays MaxPowerPoints instead).
    // Drops: saucer 1 gem, P 15% of the time; flamingo 3 gems + 2 P; turret 4 gems + 3 P;
    // any kill 2.5% bomb; the boss 20 gems + 10 P + a bomb. Items pop up the screen, then
    // fall; near her they fly in (a phone thumb can't chase pixels), and a bomb pulls in
    // everything on screen. Losing a life scatters a few P where she fell.
    // Browser units (game px per 60 fps frame) for speeds, like the enemies.
    public class Pickups : MonoBehaviour
    {
        public static Pickups Instance { get; private set; }

        public GameSession Session;
        public StageDirector Director;
        [Tooltip("Templates by PickupKind: Power, Gem, Bomb (deactivated copies are pooled).")]
        public GameObject[] Templates = new GameObject[3];

        [Header("Drops")]
        [Range(0f, 1f)] public float SaucerPowerChance = 0.15f;
        [Range(0f, 1f)] public float BombChance = 0.025f;
        public int BossGems = 20, BossPower = 10;

        [Header("Value")]
        public int GemPoints = 100;
        public int MaxPowerPoints = 500;

        [Header("Motion (browser px per frame)")]
        public float PopSpeed = 3.2f;
        public float FallSpeed = 1.7f;
        public float Gravity = 0.12f;            // px per frame per frame
        public float Height = 3f;
        public float SpinDegreesPerSecond = 180f;

        [Header("Pickup (world units)")]
        public float CollectRadius = 2.2f;
        public float MagnetRadius = 7f;
        public float MagnetSpeed = 45f;          // units per second
        public float PullSpeed = 110f;           // a bomb's pull (runs in its slow motion)
        public int MaxItems = 300;

        public int ActiveCount => _active.Count;
        public int Collected { get; private set; }
        public event Action<PickupKind, Vector3> PickedUp;    // kind, where

        class Item
        {
            public PickupKind Kind;
            public Transform T;
            public Vector2 Vel;      // browser px per frame (x right, y down the screen)
            public bool Pulled;
            public float Age;
        }

        readonly List<Item> _active = new List<Item>();
        readonly Stack<Item>[] _pools = { new Stack<Item>(), new Stack<Item>(), new Stack<Item>() };
        Transform _container;

        void Awake()
        {
            _container = new GameObject("Pickups").transform;
            foreach (var t in Templates) if (t != null) t.SetActive(false);
        }

        void OnEnable()
        {
            Instance = this;
            Enemy.Killed += OnEnemyKilled;
            if (Director != null) Director.BossDefeated += OnBossDefeated;
            if (Session != null) { Session.BombUsed += PullAll; Session.LifeLost += OnLifeLost; }
        }

        void OnDisable()
        {
            if (Instance == this) Instance = null;
            Enemy.Killed -= OnEnemyKilled;
            if (Director != null) Director.BossDefeated -= OnBossDefeated;
            if (Session != null) { Session.BombUsed -= PullAll; Session.LifeLost -= OnLifeLost; }
        }

        void OnDestroy()
        {
            if (_container != null) Destroy(_container.gameObject);
        }

        // ---- drops ------------------------------------------------------------------
        void OnEnemyKilled(Enemy e)
        {
            Vector3 p = e.transform.position;
            switch (e.Type)
            {
                case EnemyType.Saucer:
                    Drop(PickupKind.Gem, p, 1);
                    if (Random.value < SaucerPowerChance) Drop(PickupKind.Power, p, 1);
                    break;
                case EnemyType.Flamingo:
                    Drop(PickupKind.Gem, p, 3); Drop(PickupKind.Power, p, 2);
                    break;
                case EnemyType.BeachBallTurret:
                    Drop(PickupKind.Gem, p, 4); Drop(PickupKind.Power, p, 3);
                    break;
            }
            if (Random.value < BombChance) Drop(PickupKind.Bomb, p, 1);
        }

        void OnBossDefeated(Boss b)
        {
            Vector3 p = b.transform.position;
            Drop(PickupKind.Gem, p, BossGems, 1.8f);
            Drop(PickupKind.Power, p, BossPower, 1.8f);
            Drop(PickupKind.Bomb, p, 1);
        }

        void OnLifeLost()
        {
            var power = PlayerPower.Instance;
            if (power == null || Session == null || Session.Player == null) return;
            int n = power.LoseOnDeath();
            Drop(PickupKind.Power, Session.Player.transform.position, n, 1.5f);
        }

        // Scatters n items from a world position. spread scales the burst.
        public void Drop(PickupKind kind, Vector3 at, int n, float spread = 1f)
        {
            for (int i = 0; i < n && _active.Count < MaxItems; i++)
            {
                var it = Take(kind);
                if (it == null) return;
                float side = (Random.value * 2f - 1f) * 1.6f * spread;
                float up = PopSpeed * (0.6f + Random.value * 0.6f) * Mathf.Sqrt(spread);
                it.Vel = new Vector2(side, -up);                    // browser y points down the screen
                it.Pulled = false;
                it.Age = Random.value * 10f;
                it.T.position = new Vector3(at.x, Height, at.z);
                it.T.rotation = Quaternion.Euler(0f, Random.value * 360f, 0f);
                it.T.gameObject.SetActive(true);
                _active.Add(it);
            }
        }

        // A bomb: every item on screen flies to her.
        public void PullAll()
        {
            foreach (var it in _active) it.Pulled = true;
        }

        public void ClearAll()
        {
            for (int i = _active.Count - 1; i >= 0; i--) Recycle(i);
        }

        // ---- update -------------------------------------------------------------------
        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || _active.Count == 0) return;
            float f = dt * Playfield.FrameRate;                     // browser frames
            var hitbox = PlayerHitbox.Instance;
            bool canTake = hitbox != null && hitbox.isActiveAndEnabled;  // not while she's down
            Vector3 her = canTake ? hitbox.transform.position : default;
            var cam = Playfield.ViewCamera;
            float spin = SpinDegreesPerSecond * dt;
            // P coins face the camera and rock, so the letter always reads from above.
            Quaternion faceCam = cam != null ? Quaternion.LookRotation(-cam.transform.forward, Vector3.up) : Quaternion.identity;

            for (int i = _active.Count - 1; i >= 0; i--)
            {
                var it = _active[i];
                Vector3 p = it.T.position;
                Vector2 toHer = canTake ? new Vector2(her.x - p.x, her.z - p.z) : Vector2.zero;
                float d2 = toHer.sqrMagnitude;

                if (canTake && (it.Pulled || d2 < MagnetRadius * MagnetRadius))
                {
                    if (d2 < CollectRadius * CollectRadius) { Collect(it); Recycle(i); continue; }
                    float speed = it.Pulled ? PullSpeed : MagnetSpeed;
                    Vector2 step = toHer.normalized * Mathf.Min(speed * dt, Mathf.Sqrt(d2));
                    p.x += step.x; p.z += step.y;
                }
                else
                {
                    it.Vel.y = Mathf.Min(FallSpeed, it.Vel.y + Gravity * f);
                    it.Vel.x *= Mathf.Pow(0.96f, f);
                    p.x += it.Vel.x * Playfield.UnitsPerGamePixel * f;
                    p.z -= it.Vel.y * Playfield.UnitsPerGamePixel * f;
                    p.x = Mathf.Clamp(p.x, -Playfield.Width * 0.5f, Playfield.Width * 0.5f);
                    if (IsBelowScreen(cam, p)) { Recycle(i); continue; }
                }
                it.T.position = p;
                it.Age += dt;
                if (it.Kind == PickupKind.Power)
                    it.T.rotation = faceCam * Quaternion.Euler(0f, Mathf.Sin(it.Age * 5f) * 35f, 0f);
                else
                    it.T.Rotate(0f, spin, 0f, Space.World);
            }
        }

        static bool IsBelowScreen(Camera cam, Vector3 p)
        {
            if (p.z < Playfield.PlayerMinZ - 20f) return true;
            return cam != null && cam.WorldToViewportPoint(p).y < -0.05f;
        }

        void Collect(Item it)
        {
            Collected++;
            PickedUp?.Invoke(it.Kind, it.T.position);
            var score = ScoreKeeper.Instance;
            switch (it.Kind)
            {
                case PickupKind.Power:
                    var power = PlayerPower.Instance;
                    if ((power == null || !power.Add(1)) && score != null) score.AddPoints(MaxPowerPoints);
                    break;
                case PickupKind.Gem:
                    if (score != null) score.AddPoints(Mathf.RoundToInt(GemPoints * score.Multiplier));
                    break;
                case PickupKind.Bomb:
                    if ((Session == null || !Session.GiveBomb()) && score != null) score.AddPoints(MaxPowerPoints);
                    break;
            }
        }

        Item Take(PickupKind kind)
        {
            int k = (int)kind;
            if (_pools[k].Count > 0) return _pools[k].Pop();
            if (Templates == null || k >= Templates.Length || Templates[k] == null) return null;
            return new Item { Kind = kind, T = Instantiate(Templates[k], _container).transform };
        }

        void Recycle(int i)
        {
            var it = _active[i];
            it.T.gameObject.SetActive(false);
            _active.RemoveAt(i);
            _pools[(int)it.Kind].Push(it);
        }
    }
}
