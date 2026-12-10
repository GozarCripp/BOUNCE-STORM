using System;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Score, chain multiplier, graze bonus and bomb gauge, ported 1:1 from the browser:
    //
    //   Multiplier = 1 + 0.1 x chain (chain counts up to 40, so x5 at most)
    //   Enemy kill:     its score x multiplier; chain +1 (held for 110 frames); gauge +5
    //   Graze:          +20; gauge +2.5 (each bullet grazes once)
    //   Boss hit:       +5 per shot; keeps a running chain alive for at least 60 frames
    //   Scored clear:   +10 per bullet (boss phase change, boss kill, bomb)
    //   Boss kill:      8000 x stage x multiplier
    //   Hit by bullet:  chain resets
    //   Gauge 100:      a bomb (BombEarned); the gauge keeps the overflow
    //
    // Listens to the game's events; nothing calls into it.
    public class ScoreKeeper : MonoBehaviour
    {
        public static ScoreKeeper Instance { get; private set; }

        public StageDirector Director;

        [Header("Browser values")]
        public int MaxChainForMultiplier = 40;
        public float MultiplierPerChain = 0.1f;
        public float ChainFrames = 110f;
        public float BossHitChainFrames = 60f;
        public int GrazePoints = 20;
        public int BossHitPoints = 5;
        public int ClearedBulletPoints = 10;
        public int BossKillPoints = 8000;      // x stage x multiplier
        public float KillGauge = 5f;
        public float GrazeGauge = 2.5f;
        public float GaugeMax = 100f;

        public long Score { get; private set; }
        public int Chain { get; private set; }
        public float ChainFramesLeft { get; private set; }
        public float Gauge { get; private set; }
        public int Grazes { get; private set; }
        public float Multiplier => 1f + Mathf.Min(Chain, MaxChainForMultiplier) * MultiplierPerChain;
        public float GaugeFraction => GaugeMax > 0f ? Gauge / GaugeMax : 0f;

        public event Action<long> ScoreChanged;
        public event Action BombEarned;          // the bomb item gives her the bomb

        EnemyBullets _bullets;
        PlayerHitbox _hitbox;
        ShotTarget _bossTarget;

        void OnEnable()
        {
            Instance = this;
            Enemy.Killed += OnEnemyKilled;
            if (Director != null)
            {
                Director.BossArrived += OnBossArrived;
                Director.BossDefeated += OnBossDefeated;
            }
        }

        void Start()   // bullets and hitbox register themselves in OnEnable; hook them once all are awake
        {
            _bullets = EnemyBullets.Instance;
            if (_bullets != null) { _bullets.Grazed += OnGrazed; _bullets.Cleared += OnBulletsCleared; }
            _hitbox = PlayerHitbox.Instance;
            if (_hitbox != null) _hitbox.Hit += OnPlayerHit;
        }

        void OnDisable()
        {
            if (Instance == this) Instance = null;
            Enemy.Killed -= OnEnemyKilled;
            if (Director != null)
            {
                Director.BossArrived -= OnBossArrived;
                Director.BossDefeated -= OnBossDefeated;
            }
            if (_bossTarget != null) _bossTarget.Damaged -= OnBossDamaged;
            _bossTarget = null;
        }

        void OnDestroy()
        {
            if (_bullets != null) { _bullets.Grazed -= OnGrazed; _bullets.Cleared -= OnBulletsCleared; }
            if (_hitbox != null) _hitbox.Hit -= OnPlayerHit;
        }

        void Update()
        {
            ChainFramesLeft -= Time.deltaTime * Playfield.FrameRate;
            if (ChainFramesLeft <= 0f) Chain = 0;
        }

        // Score back to 0 (an Easy continue).
        public void ResetRun()
        {
            Score = 0; Chain = 0; ChainFramesLeft = 0f; Gauge = 0f; Grazes = 0;
            ScoreChanged?.Invoke(Score);
        }

        // Points from items (gems, P and bombs once she's full).
        public void AddPoints(long points) => Add(points);

        void Add(long points)
        {
            if (points == 0) return;
            Score += points;
            ScoreChanged?.Invoke(Score);
        }

        void AddGauge(float amount)
        {
            Gauge += amount;
            while (Gauge >= GaugeMax)
            {
                Gauge -= GaugeMax;
                BombEarned?.Invoke();
            }
        }

        // ---- events ----------------------------------------------------------------
        void OnEnemyKilled(Enemy e)
        {
            Add(Mathf.RoundToInt(e.ScoreValue * Multiplier));
            Chain++;
            ChainFramesLeft = ChainFrames;
            AddGauge(KillGauge);
        }

        void OnGrazed(Vector3 at)
        {
            Grazes++;
            Add(GrazePoints);
            AddGauge(GrazeGauge);
        }

        void OnBulletsCleared(int count, bool scored)
        {
            if (scored) Add((long)count * ClearedBulletPoints);
        }

        void OnPlayerHit() => Chain = 0;

        void OnBossArrived(Boss b)
        {
            if (_bossTarget == b.Target) return;   // the boss object is reused between stages
            if (_bossTarget != null) _bossTarget.Damaged -= OnBossDamaged;
            _bossTarget = b.Target;
            _bossTarget.Damaged += OnBossDamaged;
        }

        void OnBossDamaged(ShotTarget t, float damage)
        {
            Add(BossHitPoints);
            if (Chain > 0) ChainFramesLeft = Mathf.Max(ChainFramesLeft, BossHitChainFrames);
        }

        void OnBossDefeated(Boss b)
        {
            Add(Mathf.RoundToInt(BossKillPoints * Difficulty.Current.Stage * Multiplier));
        }
    }
}
