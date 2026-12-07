using Unity.Cinemachine;
using UnityEngine;

namespace BounceStorm.CameraRig
{
    // Keeps the playfield's width on screen the same on every phone shape
    // (9:16, 9:19.5, 9:21 ...). Taller phones simply see more sky and water
    // above and below instead of cropping the sides of the playfield.
    [ExecuteAlways]
    [AddComponentMenu("Cinemachine/BOUNCE STORM/Lock Horizontal FOV")]
    public class LockHorizontalFov : CinemachineExtension
    {
        [Tooltip("Horizontal field of view in degrees. 34.5 matches the browser version (50 vertical at 2:3).")]
        [Range(10f, 120f)]
        public float HorizontalFov = 34.5f;

        protected override void PostPipelineStageCallback(
            CinemachineVirtualCameraBase vcam, CinemachineCore.Stage stage, ref CameraState state, float deltaTime)
        {
            if (stage != CinemachineCore.Stage.Finalize)
                return;
            var lens = state.Lens;
            if (lens.Orthographic || lens.Aspect <= 0f)
                return;
            float halfTan = Mathf.Tan(HorizontalFov * 0.5f * Mathf.Deg2Rad) / lens.Aspect;
            lens.FieldOfView = 2f * Mathf.Atan(halfTan) * Mathf.Rad2Deg;
            state.Lens = lens;
        }
    }
}
