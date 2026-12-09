using System;
using Unity.Cinemachine;
using UnityEngine;
using BounceStorm.Gameplay;

namespace BounceStorm.CameraRig
{
    // The browser's slow-motion replay, lengthened to 5 seconds and given a set of shots.
    //   Bomb: world at 0.25x.  Death and boss defeat: 0.2x.  (Browser speeds.)
    //   The camera eases from the gameplay view into the shot and back out with the
    //   browser's curve k = min(1, sin(pi * t) * 1.6), zooming in to 72% of the field of view
    //   at the peak, while the shot itself pans, orbits or cranes for the whole replay.
    //   Shots are picked at random, never the same twice in a row; the boss gets wider ones.
    // Real time drives the replay (timeScale only slows the world), so it always lasts Duration.
    public class ReplayDirector : MonoBehaviour
    {
        public enum Kind { Bomb, Death, BossDefeat }
        public enum Shot { PushIn, Orbit, SidePan, LowFront, Crane }

        public static ReplayDirector Instance { get; private set; }

        public CinemachineCamera Gameplay;
        public CinemachineCamera ReplayCam;
        public GameSession Session;
        public StageDirector Director;

        [Header("Timing (real seconds, world speed)")]
        public float Duration = 5f;
        public float BombSpeed = 0.25f;
        public float DeathSpeed = 0.2f;
        public float BossSpeed = 0.2f;
        [Tooltip("Field of view at the peak, as a fraction of the gameplay view (browser 50 -> 36).")]
        public float ZoomFov = 0.72f;

        public bool Active { get; private set; }
        public float Progress => Active ? Mathf.Clamp01(_t / Duration) : 0f;   // 0..1
        public float Blend { get; private set; }                                // browser k
        public float Speed { get; private set; } = 1f;
        public Kind CurrentKind { get; private set; }
        public Shot CurrentShot { get; private set; }

        public event Action<Kind> Started;
        public event Action<Kind> Ended;

        float _t, _side;
        Vector3 _focus, _offset;
        Transform _subject;
        bool _boss;
        Shot _last = (Shot)(-1);
        Action _onEnd;
        float _baseFov;
        readonly System.Random _rng = new System.Random();

        void OnEnable()
        {
            Instance = this;
            if (Session != null) { Session.BombUsed += OnBomb; Session.LifeLost += OnDeath; }
            if (Director != null) Director.BossDefeated += OnBossDefeated;
        }

        void OnDisable()
        {
            if (Instance == this) Instance = null;
            if (Session != null) { Session.BombUsed -= OnBomb; Session.LifeLost -= OnDeath; }
            if (Director != null) Director.BossDefeated -= OnBossDefeated;
            if (Active) Time.timeScale = 1f;
        }

        void OnBomb()
        {
            // A bomb that kills the boss announces itself after her defeat: keep her replay.
            if (Active) return;
            // Browser focus: 20 px ahead of her.
            Play(Kind.Bomb, Session.Player.transform, new Vector3(0f, 0f, 2f), BombSpeed, false, null);
        }

        void OnDeath() => Play(Kind.Death, Session.Player.transform, Vector3.zero, DeathSpeed, false, null);

        void OnBossDefeated(Boss b) => Play(Kind.BossDefeat, b.transform, Vector3.zero, BossSpeed, true, () => b.Leave());

        // Starts a replay; a running one ends first (its finish still happens).
        // The camera follows the subject (plus offset), smoothed, for the whole replay.
        public void Play(Kind kind, Transform subject, Vector3 offset, float speed, bool boss, Action onEnd)
        {
            if (Active) Finish();
            Active = true;
            CurrentKind = kind;
            _t = 0f;
            _subject = subject;
            _offset = offset;
            _focus = SubjectPoint();
            _boss = boss;
            _onEnd = onEnd;
            _side = _rng.Next(2) == 0 ? -1f : 1f;
            CurrentShot = PickShot(boss);
            Speed = speed;
            Time.timeScale = speed;
            var view = Playfield.ViewCamera;
            _baseFov = view != null ? view.fieldOfView : 57.8f;
            if (ReplayCam != null)
            {
                ReplayCam.Priority.Value = 100;
                ApplyPose(0f);
            }
            Started?.Invoke(kind);
        }

        Vector3 SubjectPoint()
        {
            var p = (_subject != null ? _subject.position : _focus) + _offset;
            return new Vector3(p.x, 0f, p.z);
        }

        Shot PickShot(bool boss)
        {
            // The boss gets the shots that read at her size; she's too big for the side pan.
            Shot s;
            do
            {
                s = (Shot)_rng.Next(5);
            } while (s == _last || (boss && s == Shot.SidePan));
            _last = s;
            return s;
        }

        void Update()
        {
            if (!Active || (Session != null && Session.Paused)) return;
            _t += Time.unscaledDeltaTime;
            if (_t >= Duration) { Finish(); return; }
            _focus = Vector3.Lerp(_focus, SubjectPoint(), 1f - Mathf.Exp(-4f * Time.unscaledDeltaTime));
            ApplyPose(_t / Duration);
        }

        void Finish()
        {
            Active = false;
            Blend = 0f;
            if (ReplayCam != null) ReplayCam.Priority.Value = -1;
            if (Session == null || Session.Current != GameSession.State.GameOver) Time.timeScale = 1f;
            Speed = 1f;
            var end = _onEnd; _onEnd = null;
            end?.Invoke();
            Ended?.Invoke(CurrentKind);
        }

        void ApplyPose(float u)
        {
            if (ReplayCam == null || Gameplay == null) return;
            float k = Mathf.Min(1f, Mathf.Sin(u * Mathf.PI) * 1.6f);
            Blend = k;
            // Smoothstep the drift so the pan starts and lands gently.
            float s = u * u * (3f - 2f * u);
            ShotPose(CurrentShot, s, out var pos, out var look);

            // Browser: blend the camera position and the point it looks at, then look at it,
            // so the subject stays framed all through the ease in and out.
            var basePos = Gameplay.transform.position;
            var fwd = Gameplay.transform.forward;
            var baseLook = fwd.y < -0.01f ? basePos + fwd * (-basePos.y / fwd.y) : basePos + fwd * 100f;
            var p = Vector3.Lerp(basePos, pos, k);
            var l = Vector3.Lerp(baseLook, look, k);
            ReplayCam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(l - p, Vector3.up));
            var lens = ReplayCam.Lens;
            lens.FieldOfView = _baseFov * Mathf.Lerp(1f, ZoomFov, k);
            ReplayCam.Lens = lens;
        }

        // Camera position and look-at for a shot at eased time s (0..1).
        // Browser push-in: 7 up and 17 back from her, looking 1 ahead at height 5.5
        // (boss: 13 up, 42 back, looking at height 6).
        void ShotPose(Shot shot, float s, out Vector3 pos, out Vector3 look)
        {
            float r = _boss ? 2.5f : 1.3f;         // distance scale (her placeholder is 7.7 tall)
            float h = _boss ? 1.8f : 1f;           // height scale
            var f = _focus;
            var target = f + new Vector3(0f, (_boss ? 6f : 3.5f), 0f);
            switch (shot)
            {
                default:
                case Shot.PushIn:   // the prototype's shot, with a slow drift across
                    pos = f + new Vector3(Mathf.Lerp(-4f, 4f, s) * _side * r, 7f * h, Mathf.Lerp(-19f, -15f, s) * r);
                    look = f + new Vector3(0f, _boss ? 6f : 4.5f, (_boss ? 3f : 1f));
                    break;

                case Shot.Orbit:    // swings 130 degrees around her (the boss: 180, a full showcase)
                {
                    float sweep = _boss ? 90f : 65f;
                    float a = Mathf.Lerp(-sweep, sweep, s) * _side * Mathf.Deg2Rad;
                    float rad = 16f * r;
                    pos = f + new Vector3(Mathf.Sin(a) * rad, 6f * h, -Mathf.Cos(a) * rad);
                    look = target;
                    break;
                }

                case Shot.SidePan:  // low over the water from the side, tracking along her
                    pos = f + new Vector3(17f * _side * r, 3.5f * h, Mathf.Lerp(-12f, 12f, s) * r);
                    look = target + new Vector3(0f, 0f, Mathf.Lerp(-3f, 3f, s));
                    break;

                case Shot.LowFront: // in front of her, skimming the water and sliding across
                    pos = f + new Vector3(Mathf.Lerp(7f, -7f, s) * _side * r, 3f * h, 15f * r);
                    look = target;
                    break;

                case Shot.Crane:    // starts low behind her and rises while circling a little
                {
                    float a = Mathf.Lerp(-25f, 25f, s) * _side * Mathf.Deg2Rad;
                    float rad = Mathf.Lerp(10f, 15f, s) * r;
                    pos = f + new Vector3(Mathf.Sin(a) * rad, Mathf.Lerp(3f, 24f, s) * h, -Mathf.Cos(a) * rad);
                    look = target;
                    break;
                }
            }
        }
    }
}
