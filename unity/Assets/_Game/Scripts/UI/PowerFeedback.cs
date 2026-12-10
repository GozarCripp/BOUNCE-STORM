using BounceStorm.Gameplay;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace BounceStorm.UI
{
    // Everything the player sees and hears about power-ups:
    //   HUD meter   "POWER LV n" and a pink bar above the bomb gauge ("MAX" at level 10);
    //               it pulses on each P and flashes white on a level-up.
    //   Level up    a pink ring from her, "POWER UP · LV n" rising over her, a rising chime;
    //               level 10 gets a bigger gold ring, "MAX POWER!" and a longer chime.
    //   Death       "POWER DOWN" over her and a falling tone.
    //   Pickups     P blip (pitch climbs as the bar fills), gem tick, bomb chime + "+1 BOMB".
    // Placeholder sounds are synthesized here (the sound-effects item replaces them).
    // Blips are rate-limited so a bomb pulling in 50 items doesn't make noise soup.
    public class PowerFeedback : MonoBehaviour
    {
        public PlayerPower Power;
        public Pickups Pickups;
        public GameSession Session;

        [Header("HUD meter")]
        public TMP_Text Label;
        public RectTransform BarFill;            // anchorMax.x follows the progress
        public Image BarImage;

        [Header("Moments")]
        public TMP_Text Popup;                   // follows her, rises and fades
        public ShockwaveRing Ring;
        public AudioSource Audio;

        public float PopupTime = 1.3f;
        public float PopupRise = 140f;           // canvas units
        public float FlashTime = 0.4f;
        public float PulseTime = 0.12f;
        public float BlipGap = 0.04f;            // seconds between pickup sounds
        [Range(0f, 1f)] public float Volume = 0.5f;

        static readonly Color Pink = new Color(1f, 0.18f, 0.58f);
        static readonly Color Gold = new Color(1f, 0.88f, 0.3f);
        static readonly Color Violet = new Color(0.62f, 0.45f, 1f);

        AudioClip _blip, _tick, _bomb, _up, _max, _down;
        int _shownLevel;
        float _shownProgress = -1f, _flash, _pulse, _popupLeft, _lastBlip = -1f;
        Color _barColor;
        Canvas _canvas;
        RectTransform _canvasRect;
        Vector3 _popupWorld;
        readonly System.Text.StringBuilder _sb = new System.Text.StringBuilder(24);

        public float PopupLeft => _popupLeft;
        public string PopupText => Popup != null ? Popup.text : "";

        void Awake()
        {
            if (BarImage != null) _barColor = BarImage.color;
            _canvas = GetComponentInParent<Canvas>();
            if (_canvas != null) _canvasRect = (RectTransform)_canvas.transform;
            if (Popup != null) Popup.gameObject.SetActive(false);

            _blip = Sweep("P blip", 880f, 1320f, 0.09f);
            _tick = Sweep("Gem tick", 1760f, 2100f, 0.045f);
            _bomb = Notes("Bomb chime", 0.07f, 784f, 1175f, 1568f);
            _up = Notes("Level up", 0.075f, 523f, 659f, 784f, 1047f);
            _max = Notes("Max power", 0.09f, 523f, 659f, 784f, 1047f, 1319f, 1568f, 2093f);
            _down = Sweep("Power down", 520f, 180f, 0.45f);
        }

        void OnEnable()
        {
            if (Power != null) { Power.LevelChanged += OnLevelChanged; Power.LevelLost += OnLevelLost; }
            if (Pickups != null) Pickups.PickedUp += OnPickedUp;
        }

        void OnDisable()
        {
            if (Power != null) { Power.LevelChanged -= OnLevelChanged; Power.LevelLost -= OnLevelLost; }
            if (Pickups != null) Pickups.PickedUp -= OnPickedUp;
        }

        // A new run (the stage reloads) starts at her current level, quietly.
        void Start() => _shownLevel = Power != null ? Power.Level : 1;

        void OnLevelChanged(int level)
        {
            if (level <= _shownLevel) { _shownLevel = level; return; }   // drops are handled by OnLevelLost
            _shownLevel = level;
            bool max = Power != null && Power.IsMax;
            _flash = FlashTime;
            var her = HerPosition();
            if (Ring != null) Ring.Play(her, max ? Gold : Pink, max ? 420f : 220f, max ? 12f : 10f);
            Show(max ? "MAX POWER!" : "POWER UP · LV " + level, max ? Gold : Pink, her);
            Play(max ? _max : _up, 1f);
        }

        void OnLevelLost(int level)
        {
            _shownLevel = level;
            Show("POWER DOWN", Violet, HerPosition());
            Play(_down, 1f);
        }

        void OnPickedUp(PickupKind kind, Vector3 at)
        {
            switch (kind)
            {
                case PickupKind.Power:
                    _pulse = PulseTime;
                    float climb = Power != null ? Power.LevelProgress : 0f;
                    Blip(_blip, 1f + climb * 0.5f + Random.Range(-0.03f, 0.03f), 0.7f);
                    break;
                case PickupKind.Gem:
                    Blip(_tick, 1f + Random.Range(-0.08f, 0.08f), 0.35f);
                    break;
                case PickupKind.Bomb:
                    Show("+1 BOMB", Pink, at);
                    Play(_bomb, 0.9f);
                    break;
            }
        }

        Vector3 HerPosition()
        {
            var hitbox = PlayerHitbox.Instance;
            if (hitbox != null) return hitbox.transform.position;
            return Session != null && Session.Player != null ? Session.Player.transform.position : Vector3.zero;
        }

        void Show(string text, Color color, Vector3 world)
        {
            if (Popup == null) return;
            Popup.text = text;
            Popup.color = color;
            Popup.gameObject.SetActive(true);
            _popupWorld = world;
            _popupLeft = PopupTime;
        }

        void Blip(AudioClip clip, float pitch, float volume)
        {
            float now = Time.unscaledTime;
            if (now - _lastBlip < BlipGap) return;
            _lastBlip = now;
            if (Audio == null) return;
            Audio.pitch = pitch;
            Audio.PlayOneShot(clip, volume * Volume);
        }

        void Play(AudioClip clip, float volume)
        {
            if (Audio == null) return;
            Audio.pitch = 1f;
            Audio.PlayOneShot(clip, volume * Volume);
        }

        void LateUpdate()
        {
            if (Power == null) return;
            float dt = Time.unscaledDeltaTime;
            _flash = Mathf.Max(0f, _flash - dt);
            _pulse = Mathf.Max(0f, _pulse - dt);

            if (Label != null && (Power.Level != _labelLevel))
            {
                _labelLevel = Power.Level;
                _sb.Clear().Append("POWER ");
                if (Power.IsMax) _sb.Append("MAX"); else _sb.Append("LV ").Append(Power.Level);
                Label.SetText(_sb);
            }

            if (BarFill != null)
            {
                float target = Power.LevelProgress;
                // The bar runs up smoothly, but snaps back after a level-up or a loss.
                _shownProgress = target < _shownProgress ? target : Mathf.MoveTowards(_shownProgress, target, dt * 3f);
                var max = BarFill.anchorMax; max.x = _shownProgress; BarFill.anchorMax = max;
                float pulse = PulseTime > 0f ? _pulse / PulseTime : 0f;
                BarFill.parent.localScale = new Vector3(1f, 1f + 0.5f * pulse * pulse, 1f);
            }
            if (BarImage != null)
            {
                Color c = Power.IsMax ? Color.Lerp(Gold, Pink, 0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 6f)) : _barColor;
                float f = FlashTime > 0f ? _flash / FlashTime : 0f;
                BarImage.color = Color.Lerp(c, Color.white, f);
            }

            if (Popup != null && _popupLeft > 0f)
            {
                _popupLeft -= dt;
                if (_popupLeft <= 0f) { Popup.gameObject.SetActive(false); return; }
                float t = 1f - _popupLeft / PopupTime;                    // 0 -> 1
                PlacePopup(_popupWorld, PopupRise * (1f - (1f - t) * (1f - t)) + 90f);
                var c = Popup.color; c.a = t < 0.7f ? 1f : 1f - (t - 0.7f) / 0.3f; Popup.color = c;
                float pop = t < 0.12f ? Mathf.Lerp(1.35f, 1f, t / 0.12f) : 1f;
                Popup.rectTransform.localScale = Vector3.one * pop;
            }
        }

        int _labelLevel = -1;

        void PlacePopup(Vector3 world, float rise)
        {
            var cam = Camera.main != null ? Camera.main : Playfield.ViewCamera;   // replays too
            if (cam == null || _canvasRect == null) return;
            Vector2 screen = cam.WorldToScreenPoint(world);
            Camera uiCam = _canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : _canvas.worldCamera;
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(_canvasRect, screen, uiCam, out Vector2 local)) return;
            float half = Popup.rectTransform.rect.width * 0.5f;
            float edge = _canvasRect.rect.width * 0.5f - 20f - half;
            local.x = Mathf.Clamp(local.x, -edge, edge);
            local.y += rise;
            Popup.rectTransform.anchoredPosition = local;
        }

        // ---- placeholder synth --------------------------------------------------------
        const int Rate = 44100;

        // A sine sweeping from f0 to f1 with a fast attack and an exponential decay.
        static AudioClip Sweep(string name, float f0, float f1, float seconds)
        {
            int n = Mathf.CeilToInt(Rate * seconds);
            var data = new float[n];
            double phase = 0;
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)n;
                float f = Mathf.Lerp(f0, f1, t);
                phase += 2 * System.Math.PI * f / Rate;
                float env = Mathf.Min(1f, i / (Rate * 0.004f)) * Mathf.Exp(-4f * t);
                data[i] = (float)System.Math.Sin(phase) * env * 0.8f;
            }
            return Make(name, data);
        }

        // Quick rising notes (an arpeggio), each a soft square-ish bell; the last one rings.
        static AudioClip Notes(string name, float noteSeconds, params float[] freqs)
        {
            int step = Mathf.CeilToInt(Rate * noteSeconds);
            int tail = Rate / 3;
            var data = new float[step * (freqs.Length - 1) + tail];
            for (int k = 0; k < freqs.Length; k++)
            {
                int start = k * step;
                int len = k == freqs.Length - 1 ? tail : step * 2;
                for (int i = 0; i < len && start + i < data.Length; i++)
                {
                    float t = i / (float)Rate;
                    double w = 2 * System.Math.PI * freqs[k] * t;
                    float tone = (float)(System.Math.Sin(w) + 0.25 * System.Math.Sin(3 * w));
                    float env = Mathf.Min(1f, i / (Rate * 0.003f)) * Mathf.Exp(-t * (k == freqs.Length - 1 ? 7f : 14f));
                    data[start + i] += tone * env * 0.45f;
                }
            }
            return Make(name, data);
        }

        static AudioClip Make(string name, float[] data)
        {
            var clip = AudioClip.Create(name, data.Length, 1, Rate, false);
            clip.SetData(data, 0);
            return clip;
        }
    }
}
