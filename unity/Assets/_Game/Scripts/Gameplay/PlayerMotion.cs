using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Procedural motion for the player's visual (placeholder until the Blender rig):
    // a gentle float on the water, leaning into movement and banking into turns,
    // easing back when she stops. Sits on the "Visual" child, not the root,
    // so gameplay position stays exact.
    public class PlayerMotion : MonoBehaviour
    {
        public PlayerController Player;

        [Header("Float (browser: 0.2 units at 0.08 rad per frame)")]
        public float BobHeight = 0.2f;
        public float BobSpeed = 4.8f;          // radians per second

        [Header("Lean")]
        [Tooltip("Degrees of forward/back lean at full speed.")]
        public float PitchAtFullSpeed = 8f;
        [Tooltip("Degrees of bank at full sideways speed.")]
        public float BankAtFullSpeed = 9f;
        [Tooltip("Seconds to settle into a new lean.")]
        public float LeanDamping = 0.12f;

        Vector3 _restLocalPos;
        Vector2 _lean;        // x = pitch, y = bank
        Vector2 _leanVel;

        void Awake()
        {
            _restLocalPos = transform.localPosition;
            if (Player == null) Player = GetComponentInParent<PlayerController>();
        }

        void LateUpdate()
        {
            float fullSpeed = Player != null ? Player.MoveSpeed : 30f;
            Vector3 v = Player != null ? Player.Velocity : Vector3.zero;

            Vector2 target = new Vector2(
                Mathf.Clamp(v.z / fullSpeed, -1.5f, 1.5f) * PitchAtFullSpeed,
                Mathf.Clamp(-v.x / fullSpeed, -1.5f, 1.5f) * BankAtFullSpeed);
            _lean = Vector2.SmoothDamp(_lean, target, ref _leanVel, LeanDamping);

            float bob = Mathf.Sin(Time.time * BobSpeed) * BobHeight;
            transform.localPosition = _restLocalPos + new Vector3(0f, bob, 0f);
            transform.localRotation = Quaternion.Euler(_lean.x, 0f, _lean.y);
        }
    }
}
