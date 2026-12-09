using BounceStorm.Gameplay;
using TMPro;
using UnityEngine;

namespace BounceStorm.UI
{
    // Run HUD from the browser version:
    //   hearts for lives at the bottom left, bomb icons at the bottom right,
    //   "HI 00000000" at the top right, and the game-over overlay
    //   (dark screen, GAME OVER, the score, a blinking retry prompt after 1 s).
    // Icons are pre-built children that get shown or hidden; nothing is created at runtime.
    public class RunHud : MonoBehaviour
    {
        public GameSession Session;
        public ScoreKeeper Score;

        public GameObject[] LifeIcons;       // left to right
        public GameObject[] BombIcons;       // right to left
        public TMP_Text HighScoreText;

        [Header("Game over")]
        public GameObject GameOverRoot;
        public TMP_Text GameOverScoreText;
        public TMP_Text RetryText;
        public GameObject NewHighScoreText;

        [Header("Feedback")]
        public float IconPopScale = 1.4f;
        public float IconPopTime = 0.2f;

        int _shownLives = -1, _shownBombs = -1;
        long _shownHigh = -1;
        float _lifePop, _bombPop;
        readonly System.Text.StringBuilder _sb = new System.Text.StringBuilder(32);

        void Awake()
        {
            if (GameOverRoot != null) GameOverRoot.SetActive(false);
        }

        void LateUpdate()
        {
            if (Session == null) return;
            float dt = Time.unscaledDeltaTime;

            if (Session.Lives != _shownLives)
            {
                _shownLives = Session.Lives;
                ShowCount(LifeIcons, _shownLives);
            }
            if (Session.Bombs != _shownBombs)
            {
                if (_shownBombs >= 0 && Session.Bombs > _shownBombs) _bombPop = IconPopTime;   // earned one
                _shownBombs = Session.Bombs;
                ShowCount(BombIcons, _shownBombs);
            }
            _bombPop = Mathf.Max(0f, _bombPop - dt);
            Pop(BombIcons, _shownBombs - 1, _bombPop);

            if (HighScoreText != null && Session.HighScore != _shownHigh)
            {
                _shownHigh = Session.HighScore;
                _sb.Clear().Append("HI ").Append(_shownHigh.ToString("D8"));
                HighScoreText.SetText(_sb);
            }

            bool over = Session.Current == GameSession.State.GameOver;
            if (GameOverRoot != null && GameOverRoot.activeSelf != over)
            {
                GameOverRoot.SetActive(over);
                if (over)
                {
                    if (GameOverScoreText != null)
                    {
                        _sb.Clear().Append("SCORE ").Append(Score != null ? Score.Score : 0);
                        GameOverScoreText.SetText(_sb);
                    }
                    if (NewHighScoreText != null) NewHighScoreText.SetActive(Session.NewHighScore);
                }
            }
            if (over && RetryText != null)
            {
                // Browser: shown after 60 frames, on for 40 of every 60.
                bool on = Session.CanRetry && Mathf.Repeat(Time.unscaledTime, 1f) < 40f / 60f;
                if (RetryText.gameObject.activeSelf != on) RetryText.gameObject.SetActive(on);
            }
        }

        static void ShowCount(GameObject[] icons, int count)
        {
            if (icons == null) return;
            for (int i = 0; i < icons.Length; i++)
                if (icons[i] != null && icons[i].activeSelf != (i < count)) icons[i].SetActive(i < count);
        }

        void Pop(GameObject[] icons, int index, float timeLeft)
        {
            if (icons == null || index < 0 || index >= icons.Length || icons[index] == null) return;
            float k = IconPopTime > 0f ? timeLeft / IconPopTime : 0f;
            icons[index].transform.localScale = Vector3.one * Mathf.Lerp(1f, IconPopScale, k * k);
        }
    }
}
