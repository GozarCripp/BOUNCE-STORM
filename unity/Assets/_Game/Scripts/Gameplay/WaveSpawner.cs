using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Sends enemy waves like the browser version: the first after 60 frames,
    // then one every 95 frames (Easy 130, faster on later stages). Each wave is one of:
    //   40%  a diagonal line of 5 saucers (Easy 4) that sway widely
    //   30%  a zig-zag column of 5 saucers that sway a little
    //   20%  one flamingo
    //   10%  one beach-ball turret
    // Enemies are pooled per type. StageDirector pauses spawning for the boss.
    public class WaveSpawner : MonoBehaviour
    {
        [Tooltip("Enemy prefabs, indexed by EnemyType: Saucer, Flamingo, Beach-ball turret.")]
        public Enemy[] Prefabs = new Enemy[3];
        public bool Spawning = true;
        public float FirstWaveFrames = 60f;

        public int WavesSpawned { get; private set; }
        public int ActiveEnemies => _active.Count;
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
            _timer += Difficulty.Current.WaveIntervalFrames;
            SpawnWave();
        }

        public void SpawnWave()
        {
            const float W = Playfield.GameWidth;
            float r = Random.value;
            float x0 = 70f + Random.value * (W - 140f);
            int n = Difficulty.Current.Easy ? 4 : 5;

            if (r < 0.4f)
                for (int i = 0; i < n; i++) Spawn(EnemyType.Saucer, x0 + (i - 2) * 34f, -30f - i * 34f, 40f);
            else if (r < 0.7f)
                for (int i = 0; i < n; i++)
                    Spawn(EnemyType.Saucer, Mathf.Clamp(x0 + (i % 2 == 1 ? 1f : -1f) * i * 22f, 30f, W - 30f), -30f - i * 26f, 20f);
            else if (r < 0.9f)
                Spawn(EnemyType.Flamingo, x0, -40f);
            else
                Spawn(EnemyType.BeachBallTurret, 70f + Random.value * (W - 140f), -40f);
            WavesSpawned++;
        }

        public Enemy Spawn(EnemyType type, float x, float y, float amp = 0f)
        {
            int k = (int)type;
            if (Prefabs == null || k >= Prefabs.Length || Prefabs[k] == null) return null;
            Enemy e = _pools[k].Count > 0 ? _pools[k].Pop() : Instantiate(Prefabs[k], _container);
            _active.Add(e);
            e.Launch(x, y, amp, Return);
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
