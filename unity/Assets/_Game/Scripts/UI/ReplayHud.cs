using BounceStorm.CameraRig;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace BounceStorm.UI
{
    // The browser's replay overlay: a faint pink tint, black letterbox bars that slide in
    // with the camera (50 browser px at full blend), a blinking red "REPLAY" with a dot,
    // and "SLOW 0.2x" on the right, both in the bottom bar once the blend passes 0.3.
    public class ReplayHud : MonoBehaviour
    {
        public ReplayDirector Replay;
        public Image Tint;
        public RectTransform TopBar, BottomBar;
        public GameObject Labels;          // parent of the REPLAY dot/text and the speed
        public GameObject ReplayTag;       // the blinking part
        public TMP_Text SpeedText;
        public float BarHeight = 112f;     // 50 browser px x 2.25
        public float TintAlpha = 0.1f;

        float _shownSpeed = -1f;

        void LateUpdate()
        {
            float k = Replay != null && Replay.Active ? Replay.Blend : 0f;
            bool on = k > 0.001f;
            if (Tint != null)
            {
                if (Tint.gameObject.activeSelf != on) Tint.gameObject.SetActive(on);
                var c = Tint.color; c.a = TintAlpha * Mathf.Clamp01(k * 3f); Tint.color = c;
            }
            SetBar(TopBar, k);
            SetBar(BottomBar, k);

            bool labels = k > 0.3f;
            if (Labels != null && Labels.activeSelf != labels) Labels.SetActive(labels);
            if (!labels) return;
            // Browser: on for 24 of every 40 frames.
            bool blink = Mathf.Repeat(Time.unscaledTime * 60f, 40f) < 24f;
            if (ReplayTag != null && ReplayTag.activeSelf != blink) ReplayTag.SetActive(blink);
            if (SpeedText != null && !Mathf.Approximately(_shownSpeed, Replay.Speed))
            {
                _shownSpeed = Replay.Speed;
                SpeedText.SetText("SLOW " + _shownSpeed.ToString("0.##") + "×");
            }
        }

        void SetBar(RectTransform bar, float k)
        {
            if (bar == null) return;
            bool on = k > 0.001f;
            if (bar.gameObject.activeSelf != on) bar.gameObject.SetActive(on);
            var size = bar.sizeDelta; size.y = BarHeight * k; bar.sizeDelta = size;
        }
    }
}
