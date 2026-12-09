using BounceStorm.CameraRig;
using BounceStorm.Gameplay;
using UnityEngine;

namespace BounceStorm.UI
{
    // The on-screen buttons for phones (GAME_DESIGN: drag anywhere, auto-fire, plus bomb
    // and pause buttons):
    //   BOMB, bottom right in the thumb's reach, above the bomb icons. Dims when it can't
    //   fire (no bombs, just used, during a replay).
    //   Pause, top centre, away from the thumbs. The pause screen dims the game; tapping
    //   anywhere on it resumes.
    // Both hide at game over, where the game-over screen takes taps.
    public class PlayControls : MonoBehaviour
    {
        public GameSession Session;
        public UnityEngine.UI.Button BombButton;
        public CanvasGroup BombGroup;
        public UnityEngine.UI.Button PauseButton;
        public UnityEngine.UI.Button PauseScreen;    // full-screen; any tap resumes
        [Range(0f, 1f)] public float DimmedAlpha = 0.35f;

        void Awake()
        {
            if (BombButton != null) BombButton.onClick.AddListener(() => { if (Session != null) Session.TryBomb(); });
            if (PauseButton != null) PauseButton.onClick.AddListener(() => { if (Session != null) Session.SetPaused(true); });
            if (PauseScreen != null) PauseScreen.onClick.AddListener(() => { if (Session != null) Session.SetPaused(false); });
        }

        void LateUpdate()
        {
            if (Session == null) return;
            bool over = Session.Current == GameSession.State.GameOver;
            bool paused = Session.Paused;

            SetActive(BombButton, !over);
            SetActive(PauseButton, !over && !paused);
            SetActive(PauseScreen, paused);

            if (BombGroup != null && !over)
            {
                var replay = ReplayDirector.Instance;
                bool ready = !paused && Session.Current == GameSession.State.Playing && Session.Bombs > 0
                             && (replay == null || !replay.Active);
                BombGroup.alpha = ready ? 1f : DimmedAlpha;
                BombButton.interactable = ready;
            }
        }

        static void SetActive(Component c, bool on)
        {
            if (c != null && c.gameObject.activeSelf != on) c.gameObject.SetActive(on);
        }
    }
}
