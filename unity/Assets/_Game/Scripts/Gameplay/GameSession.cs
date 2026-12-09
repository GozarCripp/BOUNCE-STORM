using System;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace BounceStorm.Gameplay
{
    // One run of the game: lives, bombs, death and respawn, game over, retry and the
    // saved high score. Ported from the browser:
    //
    //   Start:    3 lives and 3 bombs (Easy 5 and 4).
    //   Bomb (X): costs a bomb; +200 frames of safety; clears every bullet (+10 each);
    //             30 damage to every enemy, 90 to the boss once she can be hit;
    //             a white shockwave ring. Locked for 50 frames after (the browser's
    //             bomb replay; the slow-motion replay comes with the replay camera).
    //   Gauge:    a full bomb gauge gives a bomb (5 at most).
    //   Hit:      a life and the chain are lost; she disappears for 70 frames, then
    //             respawns at the bottom centre with 180 frames of safety and at least
    //             2 bombs (Easy 3). No lives left: game over.
    //   Game over: the world freezes under a dark overlay; after 60 frames a tap,
    //             Z, Space or Enter starts a new run. A better score is saved.
    //
    // This is the run-state owner. The title and pause screens extend State later.
    public class GameSession : MonoBehaviour
    {
        public enum State { Playing, Dying, GameOver }

        public static GameSession Instance { get; private set; }
        public const string HighScoreKey = "BounceStorm.HighScore";

        [Header("Scene")]
        public PlayerController Player;
        public PlayerShooter Shooter;
        public PlayerHitbox Hitbox;
        [Tooltip("Hidden while she is down: her body and the hitbox marker.")]
        public GameObject[] PlayerVisuals;
        public ScoreKeeper Score;
        public StageDirector Director;
        public WaveSpawner Waves;
        public ShockwaveRing BombWave;
        public ShockwaveRing HitWave;

        [Header("Browser values")]
        public int StartLives = 3, StartLivesEasy = 5;
        public int StartBombs = 3, StartBombsEasy = 4;
        public int MaxBombs = 5;
        public int RespawnBombs = 2, RespawnBombsEasy = 3;
        public float BombSafeFrames = 200f;
        public float BombLockFrames = 50f;
        public float BombEnemyDamage = 30f;
        public float BombBossDamage = 90f;
        public float DyingFrames = 70f;
        public float RespawnSafeFrames = 180f;
        public float RetryDelayFrames = 60f;
        public Vector2 RespawnBrowserPos = new Vector2(240f, 620f);   // W/2, H-100

        public State Current { get; private set; } = State.Playing;
        public int Lives { get; private set; }
        public int Bombs { get; private set; }
        public long HighScore { get; private set; }
        public bool NewHighScore { get; private set; }
        public bool CanRetry => Current == State.GameOver && _stateTime >= RetryDelayFrames / Playfield.FrameRate;

        public event Action BombUsed;
        public event Action LifeLost;
        public event Action Respawned;
        public event Action GameOver;

        float _stateTime;         // seconds in the current state (unscaled; the world freezes at game over)
        float _bombLock;          // frames

        void OnEnable()
        {
            Instance = this;
            if (Hitbox != null) Hitbox.Hit += OnHit;
            if (Score != null) Score.BombEarned += OnBombEarned;
        }

        void OnDisable()
        {
            if (Instance == this) Instance = null;
            if (Hitbox != null) Hitbox.Hit -= OnHit;
            if (Score != null) Score.BombEarned -= OnBombEarned;
        }

        void Start()
        {
            Time.timeScale = 1f;
            bool easy = Difficulty.Current.Easy;
            Lives = easy ? StartLivesEasy : StartLives;
            Bombs = easy ? StartBombsEasy : StartBombs;
            HighScore = LoadHighScore();
        }

        void Update()
        {
            _stateTime += Time.unscaledDeltaTime;
            _bombLock -= Time.deltaTime * Playfield.FrameRate;

            switch (Current)
            {
                case State.Playing:
                    var kb = Keyboard.current;
                    if (kb != null && kb.xKey.wasPressedThisFrame) TryBomb();
                    break;

                case State.Dying:
                    if (_stateTime * Playfield.FrameRate >= DyingFrames)
                    {
                        if (Lives <= 0) EnterGameOver();
                        else Respawn();
                    }
                    break;

                case State.GameOver:
                    if (CanRetry && RetryPressed()) Retry();
                    break;
            }
        }

        // ---- bomb -------------------------------------------------------------------
        public bool TryBomb()
        {
            if (Current != State.Playing || Bombs <= 0 || _bombLock > 0f) return false;
            Bombs--;
            _bombLock = BombLockFrames;
            if (Hitbox != null) Hitbox.Protect(BombSafeFrames / Playfield.FrameRate, blink: true);
            if (EnemyBullets.Instance != null) EnemyBullets.Instance.ClearAll(scored: true);
            if (Waves != null) Waves.DamageAll(BombEnemyDamage);
            var boss = Director != null ? Director.ActiveBoss : null;
            if (boss != null && !boss.Dead && boss.Target.Hittable) boss.Target.TakeDamage(BombBossDamage);
            if (BombWave != null && Player != null) BombWave.Play(Player.transform.position, Color.white);
            BombUsed?.Invoke();
            return true;
        }

        void OnBombEarned() => Bombs = Mathf.Min(MaxBombs, Bombs + 1);

        // ---- death and respawn -------------------------------------------------------
        void OnHit()
        {
            if (Current != State.Playing) return;
            Lives = Mathf.Max(0, Lives - 1);
            if (HitWave != null && Player != null) HitWave.Play(Player.transform.position, new Color(1f, 0.24f, 0.55f, 1f), 160f, 10f);
            SetPlayerActive(false);
            Enter(State.Dying);
            LifeLost?.Invoke();
        }

        void Respawn()
        {
            if (Player != null)
            {
                var p = Playfield.FromBrowser(RespawnBrowserPos.x, RespawnBrowserPos.y, Player.transform.position.y);
                Player.transform.position = Player.ClampToView(p);
            }
            Bombs = Mathf.Max(Bombs, Difficulty.Current.Easy ? RespawnBombsEasy : RespawnBombs);
            SetPlayerActive(true);
            if (Hitbox != null) Hitbox.Protect(RespawnSafeFrames / Playfield.FrameRate, blink: true);
            Enter(State.Playing);
            Respawned?.Invoke();
        }

        void SetPlayerActive(bool on)
        {
            if (Player != null) Player.enabled = on;
            if (Shooter != null) Shooter.enabled = on;
            if (Hitbox != null) Hitbox.enabled = on;   // no hits or grazes while she's down (browser)
            if (PlayerVisuals != null)
                foreach (var g in PlayerVisuals) if (g != null) g.SetActive(on);
        }

        // ---- game over ----------------------------------------------------------------
        void EnterGameOver()
        {
            long score = Score != null ? Score.Score : 0;
            if (score > HighScore)
            {
                HighScore = score;
                NewHighScore = true;
                SaveHighScore(score);
            }
            Enter(State.GameOver);
            Time.timeScale = 0f;   // the browser stops the world behind the overlay
            GameOver?.Invoke();
        }

        static bool RetryPressed()
        {
            var kb = Keyboard.current;
            if (kb != null && (kb.zKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame))
                return true;
            var pointer = Pointer.current;
            return pointer != null && pointer.press.wasPressedThisFrame;
        }

        // A fresh run: same mode, stage 1, everything reset by reloading the stage.
        public void Retry()
        {
            Time.timeScale = 1f;
            Difficulty.Set(Difficulty.Current.Easy, 1);
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }

        void Enter(State s)
        {
            Current = s;
            _stateTime = 0f;
        }

        // ---- high score (local) -----------------------------------------------------
        public static long LoadHighScore() =>
            long.TryParse(PlayerPrefs.GetString(HighScoreKey, "0"), out long v) ? v : 0;

        static void SaveHighScore(long v)
        {
            PlayerPrefs.SetString(HighScoreKey, v.ToString());   // a long doesn't fit PlayerPrefs' int
            PlayerPrefs.Save();
        }
    }
}
