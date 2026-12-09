using BounceStorm.Gameplay;
using UnityEngine;

namespace BounceStorm.DebugTools
{
    // TEMPORARY: makes the placeholder shapes fire so bullets, hits and grazes
    // can be tested before real enemies exist. Replaced by the enemy waves item.
    // Patterns copy the browser's enemies (frame counts at 60 fps).
    public class TestBulletEmitter : MonoBehaviour
    {
        public enum Pattern { AimedSingle, AimedFan, Spinner }

        public Pattern Mode = Pattern.Spinner;
        public bool Active = true;
        [Tooltip("Respawn health when destroyed, so the test target never runs out.")]
        public bool Immortal = true;

        float _timer, _angle;
        ShotTarget _target;

        void Awake()
        {
            _target = GetComponent<ShotTarget>();
            if (_target != null)
                _target.Destroyed += t => { if (Immortal) t.ResetHealth(); };
        }

        void Update()
        {
            var bullets = EnemyBullets.Instance;
            if (!Active || bullets == null) return;
            _timer += Time.deltaTime * Playfield.FrameRate;   // in browser frames
            Vector3 from = transform.position;
            Vector3 player = PlayerHitbox.Instance != null ? PlayerHitbox.Instance.transform.position : from + Vector3.back;

            switch (Mode)
            {
                case Pattern.AimedSingle:        // saucer: 1 aimed bullet every 90 frames, 3.2 px/frame
                    if (_timer >= 90f) { _timer = 0f; bullets.Spawn(from, EnemyBullets.AimAngle(from, player), Playfield.Speed(3.2f), 0); }
                    break;
                case Pattern.AimedFan:           // flamingo: 5 aimed bullets 0.2 rad apart every 100 frames
                    if (_timer >= 100f)
                    {
                        _timer = 0f;
                        float a = EnemyBullets.AimAngle(from, player);
                        for (int i = -2; i <= 2; i++) bullets.Spawn(from, a + i * 0.2f, Playfield.Speed(2.8f), 1);
                    }
                    break;
                case Pattern.Spinner:            // turret: 2 opposite bullets every 7 frames, turning 0.33 rad
                    while (_timer >= 7f)
                    {
                        _timer -= 7f;
                        _angle += 0.33f;
                        bullets.Spawn(from, _angle, Playfield.Speed(2.4f), 2);
                        bullets.Spawn(from, _angle + Mathf.PI, Playfield.Speed(2.4f), 2);
                    }
                    break;
            }
        }
    }
}
