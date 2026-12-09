using Unity.Cinemachine;
using UnityEngine;
using BounceStorm.Gameplay;

namespace BounceStorm.CameraRig
{
    // A non-rendering copy of the gameplay camera's view. Gameplay maths (keeping her on
    // screen, where enemies enter, where shots leave the screen) uses this instead of
    // Camera.main, so a replay camera swooping around can't move the playfield's edges.
    [RequireComponent(typeof(Camera))]
    public class GameplayView : MonoBehaviour
    {
        public CinemachineCamera Gameplay;
        Camera _cam;

        void Awake()
        {
            _cam = GetComponent<Camera>();
            _cam.enabled = false;   // never renders
            Sync();
            Playfield.View = _cam;
        }

        void OnDestroy()
        {
            if (Playfield.View == _cam) Playfield.View = null;
        }

        void LateUpdate() => Sync();

        void Sync()
        {
            if (Gameplay != null)
                transform.SetPositionAndRotation(Gameplay.transform.position, Gameplay.transform.rotation);
            var main = Camera.main;
            bool replay = ReplayDirector.Instance != null && ReplayDirector.Instance.Active;
            if (main != null && !replay)
            {
                _cam.fieldOfView = main.fieldOfView;
                _cam.aspect = main.aspect;
                _cam.nearClipPlane = main.nearClipPlane;
                _cam.farClipPlane = main.farClipPlane;
            }
        }
    }
}
