using UnityEngine;

namespace BounceStorm.UI
{
    // Keeps its RectTransform inside the phone's safe area (clear of notches, camera
    // holes, rounded corners and the home bar). HUD elements anchored to its edges follow.
    // Full-screen backgrounds (replay bars, game-over and pause dims) stay outside it.
    [RequireComponent(typeof(RectTransform))]
    public class SafeAreaFitter : MonoBehaviour
    {
        Rect _applied;
        Vector2Int _screen;

        void OnEnable() => Apply(true);
        void Update() => Apply(false);

        void Apply(bool force)
        {
            var safe = Screen.safeArea;
            var screen = new Vector2Int(Screen.width, Screen.height);
            if (!force && safe == _applied && screen == _screen) return;
            _applied = safe;
            _screen = screen;
            var rt = (RectTransform)transform;
            Anchors(safe, screen, out var min, out var max);
            rt.anchorMin = min;
            rt.anchorMax = max;
            rt.offsetMin = rt.offsetMax = Vector2.zero;
        }

        // The safe area as anchors (0..1) of the full screen.
        public static void Anchors(Rect safe, Vector2 screen, out Vector2 min, out Vector2 max)
        {
            if (screen.x <= 0f || screen.y <= 0f) { min = Vector2.zero; max = Vector2.one; return; }
            min = new Vector2(Mathf.Clamp01(safe.xMin / screen.x), Mathf.Clamp01(safe.yMin / screen.y));
            max = new Vector2(Mathf.Clamp01(safe.xMax / screen.x), Mathf.Clamp01(safe.yMax / screen.y));
        }
    }
}
