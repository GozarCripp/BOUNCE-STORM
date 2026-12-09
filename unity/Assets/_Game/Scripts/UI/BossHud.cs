using BounceStorm.Gameplay;
using TMPro;
using UnityEngine;

namespace BounceStorm.UI
{
    // The boss HUD from the browser version:
    //   - health bar across the top (pink fill on a dark strip) with her name under it
    //   - a white speech bubble above her head while she taunts (110 frames per phase change)
    //   - "STAGE n CLEAR!" in the middle of the screen once she has left
    // Reads StageDirector and Boss state every frame; it owns no game state.
    public class BossHud : MonoBehaviour
    {
        public StageDirector Director;

        [Header("Health bar")]
        public GameObject BarRoot;
        public RectTransform BarFill;            // anchorMax.x follows her health
        public TMP_Text NameText;

        [Header("Taunt bubble")]
        public RectTransform Bubble;
        public TMP_Text BubbleText;
        public float BubblePopTime = 0.12f;
        public float BubbleEdgeMargin = 24f;     // canvas units from the screen sides

        [Header("Stage clear")]
        public TMP_Text ClearText;

        RectTransform _canvasRect;
        Canvas _canvas;
        float _bubbleAge;
        string _shownTaunt;

        void Awake()
        {
            _canvas = GetComponentInParent<Canvas>();
            _canvasRect = _canvas != null ? (RectTransform)_canvas.transform : null;
            Hide();
        }

        void LateUpdate()   // after the boss and camera have moved this frame
        {
            if (Director == null) { Hide(); return; }
            Boss boss = Director.ActiveBoss;
            bool fighting = boss != null && !boss.Dead;

            // Health bar and name
            if (BarRoot != null) BarRoot.SetActive(fighting);
            if (fighting)
            {
                if (BarFill != null)
                {
                    var max = BarFill.anchorMax;
                    max.x = boss.HealthFraction;
                    BarFill.anchorMax = max;
                }
                if (NameText != null && NameText.text != boss.Current.Name) NameText.text = boss.Current.Name;
            }

            // Taunt bubble
            bool taunting = fighting && boss.TauntFrames > 0f;
            if (Bubble != null)
            {
                if (taunting)
                {
                    if (!Bubble.gameObject.activeSelf || _shownTaunt != boss.TauntText)
                    {
                        Bubble.gameObject.SetActive(true);
                        _shownTaunt = boss.TauntText;
                        if (BubbleText != null) BubbleText.text = _shownTaunt;
                        _bubbleAge = 0f;
                    }
                    _bubbleAge += Time.unscaledDeltaTime;   // pops at full speed even in slow motion
                    PlaceBubble(boss.TauntAnchor);
                    float k = BubblePopTime > 0f ? Mathf.Clamp01(_bubbleAge / BubblePopTime) : 1f;
                    Bubble.localScale = Vector3.one * Mathf.Lerp(0.6f, 1f, 1f - (1f - k) * (1f - k));   // ease-out pop
                }
                else if (Bubble.gameObject.activeSelf)
                {
                    Bubble.gameObject.SetActive(false);
                    _shownTaunt = null;
                }
            }

            // Stage clear
            if (ClearText != null)
            {
                bool clear = Director.StageClear;
                if (ClearText.gameObject.activeSelf != clear) ClearText.gameObject.SetActive(clear);
                if (clear)
                {
                    string s = $"STAGE {Director.Stage} CLEAR!";
                    if (ClearText.text != s) ClearText.text = s;
                }
            }
        }

        void PlaceBubble(Vector3 world)
        {
            var cam = Camera.main;
            if (cam == null || _canvasRect == null) return;
            Vector2 screen = cam.WorldToScreenPoint(world);
            Camera uiCam = _canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : _canvas.worldCamera;
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(_canvasRect, screen, uiCam, out Vector2 local)) return;

            // Keep the whole bubble on screen as she sways to the sides.
            float half = Bubble.rect.width * 0.5f;
            float edge = _canvasRect.rect.width * 0.5f - BubbleEdgeMargin - half;
            local.x = Mathf.Clamp(local.x, -edge, edge);
            Bubble.anchoredPosition = local;
        }

        void Hide()
        {
            if (BarRoot != null) BarRoot.SetActive(false);
            if (Bubble != null) Bubble.gameObject.SetActive(false);
            if (ClearText != null) ClearText.gameObject.SetActive(false);
        }
    }
}
