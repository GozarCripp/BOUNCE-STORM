using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Drives the player model's Animator (Player.controller): leans with her sideways speed,
    // flinches when she loses a life, and plays her defeat on the last one. Sits on the model.
    // The Animator goes back to idle by itself when the session switches her visuals off and on.
    [RequireComponent(typeof(Animator))]
    public class PlayerAnim : MonoBehaviour
    {
        static readonly int Lean = Animator.StringToHash("Lean"), Hit = Animator.StringToHash("Hit"), Defeat = Animator.StringToHash("Defeat");

        Animator _anim;
        PlayerController _player;
        GameSession _session;

        void Awake()
        {
            _anim = GetComponent<Animator>();
            _player = GetComponentInParent<PlayerController>();
        }

        void Start()
        {
            _session = GameSession.Instance;
            if (_session != null) _session.LifeLost += OnLifeLost;
        }

        void OnDestroy()
        {
            if (_session != null) _session.LifeLost -= OnLifeLost;
        }

        void OnLifeLost() => _anim.SetTrigger(_session.Lives > 0 ? Hit : Defeat);

        void Update()
        {
            if (_player == null) return;
            float lean = _player.enabled ? Mathf.Clamp(_player.Velocity.x / _player.MoveSpeed, -1f, 1f) : 0f;
            _anim.SetFloat(Lean, lean, 0.1f, Time.deltaTime);
        }
    }
}
