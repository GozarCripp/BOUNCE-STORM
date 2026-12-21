using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Sends enemy waves like the browser version: the first after 60 frames,
    // then one every 95 frames (Easy 130, faster on later stages and as a stage heats up).
    // Each wave is one of (balance pass: the browser's top-down waves left the bottom
    // centre too safe, so the last two shapes come in from the sides):
    //   20%  a diagonal line of 5 saucers (Easy 4) that sway widely
    //   10%  a zig-zag column of 5 saucers that sway a little
    //   15%  one flamingo
    //   10%  one beach-ball turret
    //   25%  crossers: a line of saucers flying straight across low down, beside her rather
    //        than in front of her shots, firing at her from the side
    //   20%  swoopers: a chain of saucers diving in a U down to her row, so camping the
    //        bottom centre means getting out of their way (Easy: the U stays above her)
    // With SideWaves off it's the browser's mix: line 40%, column 30%, flamingo 20%, turret 10%.
    // Enemies are pooled per type. StageDirector pauses spawning for the boss.
    public class WaveSpawner : MonoBehaviour
    {
        [Tooltip("Enemy prefabs, indexed by EnemyType: Saucer, Flamingo, Beach-ball turret.")]
        public Enemy[] Prefabs = new Enemy[3];
        public bool Spawning = true;
        public float FirstWaveFrames = 60f;
        [Tooltip("Balance pass: add crossers and swoopers to the mix. Off = the browser's waves.")]
        public bool SideWaves = true;

        public IReadOnlyList<Enemy> Active => _active;

        readonly List<Enemy> _active = new List<Enemy>();
        readonly Stack<Enemy>[] _pools = { new Stack<Enemy>(), new Stack<Enemy>(), new Stack<Enemy>() };
        Transform _container;
        float _timer;

        void Awake()
        {
            _container = new GameObject("Enemies").transform;
            _timer = FirstWaveFrames;
        }

        void Update()
        {
            if (!Spawning) return;
            _timer -= Time.deltaTime * Playfield.FrameRate;
            if (_timer > 0f) return;
            _timer += Difficulty.Current.WaveIntervalNow;
            SpawnWave();
        }

        public void SpawnWave()
        {
            const float W = Playfield.GameWidth;
            float r = Random.value;
            if (!SideWaves) r = BrowserMix(r);
            float x0 = 70f + Random.value * (W - 140f);
            int n = Difficulty.Current.Easy ? 4 : 5;

            if (r < 0.2f)
                for (int i = 0; i < n; i++) Spawn(EnemyType.Saucer, x0 + (i - 2) * 34f, -30f - i * 34f, 40f);
            else if (r < 0.3f)
                for (int i = 0; i < n; i++)
                    Spawn(EnemyType.Saucer, Mathf.Clamp(x0 + (i % 2 == 1 ? 1f : -1f) * i * 22f, 30f, W - 30f), -30f - i * 26f, 20f);
            else if (r < 0.45f)
                Spawn(EnemyType.Flamingo, x0, -40f);
            else if (r < 0.55f)
                Spawn(EnemyType.BeachBallTurret, 70f + Random.value * (W - 140f), -40f);
            else if (r < 0.8f)
                SpawnCrossers(n);
            else
                SpawnSwoopers(n);
        }

        // Maps a roll onto the browser's 40/30/20/10 mix, in this mix's bands.
        static float BrowserMix(float r) =>
            r < 0.4f ? r / 0.4f * 0.2f
            : r < 0.7f ? 0.2f + (r - 0.4f) / 0.3f * 0.1f
            : r < 0.9f ? 0.3f + (r - 0.7f) / 0.2f * 0.15f
            : 0.45f + (r - 0.9f) / 0.1f * 0.1f * 0.999f;

        [Header("Side waves (browser px)")]
        // She starts at y = 620. Anything right in front of her dies to her shots at once,
        // so these come in level with her or beside her.
        public Vector2 CrossHeight = new Vector2(430f, 560f);     // a random height in this range
        public Vector2 CrossHeightEasy = new Vector2(360f, 470f);
        public float SwoopTop = 60f;
        public float SwoopDepth = 590f, SwoopDepthEasy = 470f;    // lowest point: top + depth (650 / 530)

        // A line flying straight across, from a random side.
        public void SpawnCrossers(int n, int dir = 0, float y = -1f)
        {
            if (dir == 0) dir = Random.value < 0.5f ? 1 : -1;
            var range = Difficulty.Current.Easy ? CrossHeightEasy : CrossHeight;
            if (y < 0f) y = Random.Range(range.x, range.y);
            for (int i = 0; i < n; i++)
                Spawn(EnemyType.Saucer, EntryX(dir, i, 40f), y, 0f, EnemyPath.Cross, dir);
        }

        // A chain diving in a U through the bottom centre, from a random side.
        public void SpawnSwoopers(int n, int dir = 0)
        {
            if (dir == 0) dir = Random.value < 0.5f ? 1 : -1;
            float depth = Difficulty.Current.Easy ? SwoopDepthEasy : SwoopDepth;
            for (int i = 0; i < n; i++)
                Spawn(EnemyType.Saucer, EntryX(dir, i, 46f), SwoopTop, 0f, EnemyPath.Swoop, dir, depth);
        }

        // Start just past the side it enters from, one gap further out per enemy in the line,
        // so the line streams in one after another.
        static float EntryX(int dir, int i, float gap) =>
            dir > 0 ? -40f - i * gap : Playfield.GameWidth + 40f + i * gap;

        public Enemy Spawn(EnemyType type, float x, float y, float amp = 0f,
            EnemyPath path = EnemyPath.Drift, int dir = 0, float depth = 0f)
        {
            int k = (int)type;
            if (Prefabs == null || k >= Prefabs.Length || Prefabs[k] == null) return null;
            Enemy e = _pools[k].Count > 0 ? _pools[k].Pop() : Instantiate(Prefabs[k], _container);
            _active.Add(e);
            e.Launch(x, y, amp, Return, path, dir, depth);
            return e;
        }

        void Return(Enemy e)
        {
            _active.Remove(e);
            _pools[(int)e.Type].Push(e);
        }

        // Bomb blast: damages every enemy on screen; the ones it destroys score as kills.
        public void DamageAll(float damage)
        {
            for (int i = _active.Count - 1; i >= 0; i--)
            {
                if (i >= _active.Count) continue;      // a kill removed more than one entry
                var e = _active[i];
                if (e.Alive) e.Target.TakeDamage(damage);
            }
        }

        // Removes every enemy on screen without scoring (boss kill, game over).
        public void ClearAll()
        {
            for (int i = _active.Count - 1; i >= 0; i--)
                _active[i].Release();
        }

        void OnDestroy()
        {
            if (_container != null) Destroy(_container.gameObject);
        }
    }
}
