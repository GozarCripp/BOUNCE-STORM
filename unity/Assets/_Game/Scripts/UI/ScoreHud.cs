using BounceStorm.Gameplay;
using TMPro;
using UnityEngine;

namespace BounceStorm.UI
{
    // Score HUD from the browser version:
    //   "SCORE 00000000" top left; "CHAIN n  x1.5" under it while the chain is above 1;
    //   the bomb gauge as a thin aqua bar at the bottom left.
    // Small juice on top: the chain text pops when it grows, and the gauge flashes
    // white when it fills and earns a bomb.
    public class ScoreHud : MonoBehaviour
    {
        public ScoreKeeper Score;
        public TMP_Text ScoreText;
        public TMP_Text ChainText;
        public RectTransform GaugeFill;              // anchorMax.x follows the gauge
        public UnityEngine.UI.Image GaugeFillImage;

        public float ChainPopScale = 1.25f;
        public float ChainPopTime = 0.15f;
        public float GaugeFlashTime = 0.35f;

        long _shownScore = -1;
        int _shownChain = -1;
        float _chainPop, _gaugeFlash;
        Color _gaugeColor;
        readonly System.Text.StringBuilder _sb = new System.Text.StringBuilder(32);

        void Awake()
        {
            if (GaugeFillImage != null) _gaugeColor = GaugeFillImage.color;
        }

        void OnEnable()
        {
            if (Score != null) Score.BombEarned += OnBombEarned;
        }

        void OnDisable()
        {
            if (Score != null) Score.BombEarned -= OnBombEarned;
        }

        void OnBombEarned() => _gaugeFlash = GaugeFlashTime;

        void LateUpdate()
        {
            if (Score == null) return;
            float dt = Time.unscaledDeltaTime;

            if (ScoreText != null && Score.Score != _shownScore)
            {
                _shownScore = Score.Score;
                _sb.Clear().Append("SCORE ").Append(_shownScore.ToString("D8"));
                ScoreText.SetText(_sb);
            }

            if (ChainText != null)
            {
                int chain = Score.Chain;
                bool show = chain > 1;
                if (ChainText.gameObject.activeSelf != show) ChainText.gameObject.SetActive(show);
                if (chain != _shownChain)
                {
                    if (chain > _shownChain && show) _chainPop = ChainPopTime;
                    _shownChain = chain;
                    if (show)
                    {
                        _sb.Clear().Append("CHAIN ").Append(chain).Append("  ×").Append(Score.Multiplier.ToString("0.0"));
                        ChainText.SetText(_sb);
                    }
                }
                _chainPop = Mathf.Max(0f, _chainPop - dt);
                float k = ChainPopTime > 0f ? _chainPop / ChainPopTime : 0f;
                ChainText.rectTransform.localScale = Vector3.one * Mathf.Lerp(1f, ChainPopScale, k * k);
            }

            if (GaugeFill != null)
            {
                var max = GaugeFill.anchorMax;
                max.x = Mathf.Clamp01(Score.GaugeFraction);
                GaugeFill.anchorMax = max;
            }
            if (GaugeFillImage != null)
            {
                _gaugeFlash = Mathf.Max(0f, _gaugeFlash - dt);
                float f = GaugeFlashTime > 0f ? _gaugeFlash / GaugeFlashTime : 0f;
                GaugeFillImage.color = Color.Lerp(_gaugeColor, Color.white, f);
            }
        }
    }
}
