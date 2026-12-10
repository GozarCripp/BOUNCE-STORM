using System;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Runs a stage like the browser version: waves for 1,700 frames (about 28 s),
    // then the boss, with no waves while she's on screen. Beating her clears every
    // bullet and enemy and gives the player 500 frames of safety; once she has left,
    // "stage clear" lasts 160 frames and the next stage begins (harder, next boss).
    public class StageDirector : MonoBehaviour
    {
        public WaveSpawner Waves;
        public Boss BossPrefab;
        public float BossAfterFrames = 1700f;
        public float ClearFrames = 160f;
        public float SafeFramesAfterBoss = 500f;

        public int Stage => Difficulty.Current.Stage;
        public float StageFrames { get; private set; }
        public float ClearFramesLeft { get; private set; }
        public bool StageClear => ClearFramesLeft > 0f;
        public Boss ActiveBoss => _boss != null && _boss.gameObject.activeSelf ? _boss : null;

        public event Action<Boss> BossArrived;
        public event Action<Boss> BossDefeated;     // score hooks in here
        public event Action<int> StageCleared;      // the stage just beaten
        public event Action<int> StageStarted;

        Boss _boss;
        bool _bossOut;

        void Start()
        {
            Difficulty.Heat = 0f;
            Difficulty.Set(Difficulty.Current.Easy, Difficulty.Current.Stage);   // apply bullet speed
            StageStarted?.Invoke(Stage);
        }

        void Update()
        {
            float dt = Time.deltaTime * Playfield.FrameRate;

            if (!_bossOut && !StageClear)
            {
                StageFrames += dt;
                if (StageFrames > BossAfterFrames) SpawnBoss();
            }
            Difficulty.Heat = Mathf.Clamp01(StageFrames / BossAfterFrames);
            if (Waves != null) Waves.Spawning = !_bossOut && !StageClear;

            if (StageClear && (ClearFramesLeft -= dt) <= 0f)
            {
                ClearFramesLeft = 0f;
                Difficulty.Set(Difficulty.Current.Easy, Stage + 1);
                StageStarted?.Invoke(Stage);
            }
        }

        public void SpawnBoss()
        {
            if (_bossOut || BossPrefab == null) return;
            if (_boss == null)
            {
                _boss = Instantiate(BossPrefab);
                _boss.Defeated += OnBossDefeated;
                _boss.Finished += OnBossFinished;
            }
            _bossOut = true;
            _boss.Launch(Stage, Difficulty.Current.Easy);
            BossArrived?.Invoke(_boss);
        }

        void OnBossDefeated(Boss b)
        {
            if (EnemyBullets.Instance != null) EnemyBullets.Instance.ClearAll(scored: true);
            if (Waves != null) Waves.ClearAll();
            if (PlayerHitbox.Instance != null) PlayerHitbox.Instance.Protect(SafeFramesAfterBoss / Playfield.FrameRate);
            BossDefeated?.Invoke(b);
        }

        void OnBossFinished(Boss b)
        {
            _bossOut = false;
            StageFrames = 0f;
            ClearFramesLeft = ClearFrames;
            StageCleared?.Invoke(Stage);
        }

        void OnDestroy()
        {
            if (_boss != null) Destroy(_boss.gameObject);
        }
    }
}
