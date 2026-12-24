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
    //   Modes (GAME_DESIGN.md: clearly separate; Easy = bigger hitbox, continues):
    //     Easy has the browser's Easy numbers plus a 3 px hitbox (Arcade 2.5 px) and
    //     unlimited continues: on game over a 10 s CONTINUE? countdown; continuing
    //     resumes where she fell with full lives, and the score starts again from 0
    //     (the run's score is saved first). Each mode keeps its own high score.
    //     The mode is switched on the game-over screen (keys 1/2 in the editor),
    //     saved, and applies from the next run.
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
        public float HitRadiusArcade = 0.25f;   // browser 2.5 px
        public float HitRadiusEasy = 0.3f;      // browser 3 px
        public float ContinueSeconds = 10f;
        public float ContinueDelaySeconds = 1f; // so a tap meant for the game doesn't continue by accident

        public State Current { get; private set; } = State.Playing;
        public int Lives { get; private set; }
        public int Bombs { get; private set; }
        public long HighScore { get; private set; }
        public bool NewHighScore { get; private set; }
        public bool CanRetry => Current == State.GameOver && !OfferingContinue && _stateTime >= RetryDelayFrames / Playfield.FrameRate;
        public bool Easy => Difficulty.Current.Easy;
        public bool OfferingContinue { get; private set; }
        public float ContinueSecondsLeft { get; private set; }
        public bool CanContinue => OfferingContinue && _stateTime >= ContinueDelaySeconds;
        public bool NextRunEasy { get; private set; }   // the mode the next run will use
        public bool Paused { get; private set; }
        public bool CanPause => Current != State.GameOver;

        public event Action BombUsed;
        public event Action LifeLost;
        public event Action Respawned;
        public event Action GameOver;
        public event Action<bool> PauseChanged;

        float _stateTime;         // seconds in the current state (unscaled; the world freezes at game over)
        float _bombLock;          // frames
        float _resumeTimeScale = 1f;
        bool _downShown;
        public BounceStorm.CameraRig.ReplayDirector Replay;

        void Awake()
        {
            Application.targetFrameRate = 60;   // Android runs at 30 fps unless told otherwise

            // The saved mode applies at the start of each run (scene load).
            Difficulty.Set(Difficulty.LoadEasy(), Difficulty.Current.Stage);
            NextRunEasy = Difficulty.Current.Easy;
        }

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
            HighScore = LoadHighScore(easy);
            if (Hitbox != null)
            {
                Hitbox.HitRadius = easy ? HitRadiusEasy : HitRadiusArcade;
                Hitbox.DotScale *= Hitbox.HitRadius / HitRadiusArcade;          // the marker shows the real size
                Hitbox.DotFocusScale *= Hitbox.HitRadius / HitRadiusArcade;
            }
        }

        void Update()
        {
            var keys = Keyboard.current;
            if (keys != null && (keys.pKey.wasPressedThisFrame || keys.escapeKey.wasPressedThisFrame)) TogglePause();
            if (Paused) return;   // the world, the replay and every timer wait

            _stateTime += Time.unscaledDeltaTime;
            _bombLock -= Time.deltaTime * Playfield.FrameRate;

            switch (Current)
            {
                case State.Playing:
                    var kb = Keyboard.current;
                    if (kb != null && kb.xKey.wasPressedThisFrame) TryBomb();
                    break;

                case State.Dying:
                    // Browser: she stays in view through the death replay and pops at 70%.
                    if (!_downShown && (Replay == null || !Replay.Active || Replay.Progress >= 0.7f)) ShowDown();
                    if (_stateTime * Playfield.FrameRate >= DyingFrames && (Replay == null || !Replay.Active))
                    {
                        if (Lives <= 0) EnterGameOver();
                        else Respawn();
                    }
                    break;

                case State.GameOver:
                    var k = Keyboard.current;
                    if (k != null && k.digit1Key.wasPressedThisFrame) SetNextMode(true);
                    if (k != null && k.digit2Key.wasPressedThisFrame) SetNextMode(false);
                    if (OfferingContinue)
                    {
                        ContinueSecondsLeft -= Time.unscaledDeltaTime;
                        if (CanContinue && RetryPressed()) Continue();
                        else if (ContinueSecondsLeft <= 0f) { OfferingContinue = false; _stateTime = 0f; }
                    }
                    else if (CanRetry && RetryPressed()) Retry();
                    break;
            }
        }

        // ---- bomb -------------------------------------------------------------------
        public bool TryBomb()
        {
            if (Current != State.Playing || Paused || Bombs <= 0 || _bombLock > 0f) return false;
            if (Replay != null && Replay.Active) return false;   // browser: no bomb during a replay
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

        void OnBombEarned() => GiveBomb();

        // +1 bomb (gauge or bomb item). False when the stock is already full.
        public bool GiveBomb()
        {
            if (Bombs >= MaxBombs) return false;
            Bombs++;
            return true;
        }

        // ---- death and respawn -------------------------------------------------------
        void OnHit()
        {
            if (Current != State.Playing) return;
            Lives = Mathf.Max(0, Lives - 1);
            SetPlayerActive(false, keepVisuals: true);
            _downShown = false;
            Enter(State.Dying);
            LifeLost?.Invoke();
        }

        // She vanishes with a pink ring.
        void ShowDown()
        {
            _downShown = true;
            if (HitWave != null && Player != null) HitWave.Play(Player.transform.position, new Color(1f, 0.24f, 0.55f, 1f), 160f, 10f);
            if (PlayerVisuals != null)
                foreach (var g in PlayerVisuals) if (g != null) g.SetActive(false);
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

        void SetPlayerActive(bool on, bool keepVisuals = false)
        {
            if (Player != null) Player.enabled = on;
            if (Shooter != null) Shooter.Firing = on;   // shots in flight keep going (death replay)
            if (Hitbox != null) Hitbox.enabled = on;   // no hits or grazes while she's down (browser)
            if (PlayerVisuals != null && !keepVisuals)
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
                SaveHighScore(Easy, score);
            }
            Enter(State.GameOver);
            OfferingContinue = Easy;
            ContinueSecondsLeft = ContinueSeconds;
            Time.timeScale = 0f;   // the browser stops the world behind the overlay
            GameOver?.Invoke();
        }

        static bool RetryPressed()
        {
            var kb = Keyboard.current;
            if (kb != null && (kb.zKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame))
                return true;
            var pointer = Pointer.current;
            if (pointer == null || !pointer.press.wasPressedThisFrame) return false;
            // A tap on a button (the mode switch) isn't a retry.
            return !PointerUi.IsOverUi(pointer.position.ReadValue());
        }

        // Easy only: carry on from here with full lives; the score starts again from 0.
        public void Continue()
        {
            if (Current != State.GameOver || !OfferingContinue) return;
            OfferingContinue = false;
            NewHighScore = false;
            if (Score != null) Score.ResetRun();
            Lives = StartLivesEasy;
            Time.timeScale = 1f;
            Respawn();
        }

        // Chooses the mode for the next run (saved on the device).
        public void SetNextMode(bool easy)
        {
            NextRunEasy = easy;
            Difficulty.SaveMode(easy);
        }

        public void ToggleNextMode() => SetNextMode(!NextRunEasy);

        // A fresh run: the chosen mode, stage 1, everything reset by reloading the stage.
        public void Retry()
        {
            Time.timeScale = 1f;
            Difficulty.Set(NextRunEasy, 1);
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }

        void Enter(State s)
        {
            Current = s;
            _stateTime = 0f;
        }

        // ---- high score (local) -----------------------------------------------------
        // Separate high scores per mode (Arcade keeps the original key).
        public static string HighScoreKeyFor(bool easy) => easy ? HighScoreKey + ".Easy" : HighScoreKey;

        public static long LoadHighScore(bool easy) =>
            long.TryParse(PlayerPrefs.GetString(HighScoreKeyFor(easy), "0"), out long v) ? v : 0;

        // ---- pause ------------------------------------------------------------------
        // Freezes everything, a running replay included (it keeps its slow speed for after).
        public void SetPaused(bool pause)
        {
            if (pause == Paused || (pause && !CanPause)) return;
            Paused = pause;
            if (pause) { _resumeTimeScale = Time.timeScale; Time.timeScale = 0f; }
            else Time.timeScale = _resumeTimeScale;
            PauseChanged?.Invoke(pause);
        }

        public void TogglePause() => SetPaused(!Paused);

        // Phones: leaving the app (home, a call) pauses the run, and a record score is kept
        // in case it never comes back. In the editor, focus changes are ignored.
        void OnApplicationPause(bool paused)
        {
            if (!paused) return;
            SaveIfRecord();
            if (!Application.isEditor) SetPaused(true);
        }

        void OnApplicationFocus(bool focused)
        {
            if (!focused && !Application.isEditor) SetPaused(true);
        }

        void OnApplicationQuit() => SaveIfRecord();

        void SaveIfRecord()
        {
            long score = Score != null ? Score.Score : 0;
            if (score <= LoadHighScore(Easy)) return;
            HighScore = score;
            SaveHighScore(Easy, score);
        }

        static void SaveHighScore(bool easy, long v)
        {
            PlayerPrefs.SetString(HighScoreKeyFor(easy), v.ToString());   // a long doesn't fit PlayerPrefs' int
            PlayerPrefs.Save();
        }
    }
}
