using BounceStorm.Gameplay;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace BounceStorm.UI
{
    // What the player hears (and feels) in a fight: a tick when her shots land, a pop when an
    // enemy dies, a harsh drop and a buzz of the phone when she is hit. Bullet hell keeps the
    // eyes on her own position, so the ears carry whether the shots are connecting.
    // Adds itself to every scene; placeholder sounds are synthesized here (like PowerFeedback's).
    public class CombatSounds : MonoBehaviour
    {
        const float Volume = 0.5f;
        const float HitGap = 0.06f;      // seconds: dozens of shots land each second
        const float KillGap = 0.03f;

        AudioSource _audio;
        AudioClip _hit, _kill, _hurt;
        float _lastHit = -1f, _lastKill = -1f;
        PlayerHitbox _hitbox;

        public int Played { get; private set; }   // for the tests

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;   // no doubles when the editor skips the domain reload
            SceneManager.sceneLoaded += OnSceneLoaded;
        }

        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (mode == LoadSceneMode.Single) new GameObject(nameof(CombatSounds)).AddComponent<CombatSounds>();
        }

        void Awake()
        {
            _audio = gameObject.AddComponent<AudioSource>();
            _audio.playOnAwake = false;
            _hit = Clip("Shot hit", 0.035f, 2400f, 1500f, 0.5f);
            _kill = Clip("Enemy pop", 0.16f, 520f, 90f, 0.6f);
            _hurt = Clip("Player hit", 0.5f, 700f, 70f, 0.35f);
        }

        void OnEnable()
        {
            ShotTarget.AnyDamaged += OnDamaged;
            Enemy.Killed += OnKilled;
        }

        void Start()
        {
            _hitbox = PlayerHitbox.Instance;
            if (_hitbox != null) _hitbox.Hit += OnPlayerHit;
        }

        void OnDisable()
        {
            ShotTarget.AnyDamaged -= OnDamaged;
            Enemy.Killed -= OnKilled;
            if (_hitbox != null) _hitbox.Hit -= OnPlayerHit;
        }

        void OnDamaged(ShotTarget t)
        {
            if (Time.unscaledTime - _lastHit < HitGap) return;
            _lastHit = Time.unscaledTime;
            Play(_hit, Random.Range(0.9f, 1.1f), 0.25f);
        }

        void OnKilled(Enemy e)
        {
            if (Time.unscaledTime - _lastKill < KillGap) return;
            _lastKill = Time.unscaledTime;
            Play(_kill, Random.Range(0.85f, 1.15f), 0.7f);
        }

        void OnPlayerHit()
        {
            Play(_hurt, 1f, 1f);
            Handheld.Vibrate();
        }

        void Play(AudioClip clip, float pitch, float volume)
        {
            _audio.pitch = pitch;
            _audio.PlayOneShot(clip, volume * Volume);
            Played++;
        }

        // A sine sweeping f0 -> f1 mixed with noise, fast attack, exponential decay, faded out at the end.
        static AudioClip Clip(string name, float seconds, float f0, float f1, float noise)
        {
            const int rate = 44100;
            int n = Mathf.CeilToInt(rate * seconds);
            var data = new float[n];
            var rng = new System.Random(n);
            double phase = 0;
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)n;
                phase += 2 * System.Math.PI * Mathf.Lerp(f0, f1, t) / rate;
                float tone = (float)System.Math.Sin(phase) * (1f - noise) + ((float)rng.NextDouble() * 2f - 1f) * noise;
                float env = Mathf.Min(1f, i / (rate * 0.003f)) * Mathf.Exp(-4f * t) * Mathf.Min(1f, (n - i) / (rate * 0.005f));
                data[i] = tone * env * 0.8f;
            }
            var clip = AudioClip.Create(name, n, 1, rate, false);
            clip.SetData(data, 0);
            return clip;
        }
    }
}
