#if DEVELOPMENT_BUILD
using System;
using Unity.Profiling;
using UnityEngine;

namespace BounceStorm
{
    /// <summary>
    /// Development builds only: every 5 seconds writes one "PERF" line to the device log (adb logcat -s Unity)
    /// with frame times and the main costs, so the phone can be profiled while someone plays.
    /// </summary>
    public class PerfLog : MonoBehaviour
    {
        const float Window = 5f;

        static readonly (ProfilerCategory cat, string name, string label, double scale)[] Stats =
        {
            (ProfilerCategory.Internal, "Main Thread", "main", 1e-6),            // ns -> ms
            (ProfilerCategory.Scripts, "BehaviourUpdate", "update", 1e-6),
            (ProfilerCategory.Scripts, "LateBehaviourUpdate", "late", 1e-6),
            (ProfilerCategory.Memory, "GC Allocated In Frame", "gcKB", 1.0 / 1024),
            (ProfilerCategory.Render, "Draw Calls Count", "draws", 1),
            (ProfilerCategory.Render, "SetPass Calls Count", "setpass", 1),
            (ProfilerCategory.Render, "Batches Count", "batches", 1),
            (ProfilerCategory.Render, "Triangles Count", "tris", 1),
        };

        readonly ProfilerRecorder[] _recorders = new ProfilerRecorder[Stats.Length];
        readonly double[] _sums = new double[Stats.Length];
        readonly float[] _frameMs = new float[2048];
        readonly FrameTiming[] _timing = new FrameTiming[1];
        double _cpuMs, _gpuMs;
        int _frames, _timed;
        float _elapsed;

        [RuntimeInitializeOnLoadMethod]
        static void Boot()
        {
            var go = new GameObject(nameof(PerfLog));
            DontDestroyOnLoad(go);
            go.AddComponent<PerfLog>();
        }

        void OnEnable()
        {
            for (int i = 0; i < Stats.Length; i++)
                _recorders[i] = ProfilerRecorder.StartNew(Stats[i].cat, Stats[i].name);
            Debug.Log($"PERF start {SystemInfo.deviceModel} {SystemInfo.graphicsDeviceName} {SystemInfo.graphicsDeviceType} " +
                      $"{Screen.width}x{Screen.height} display {Screen.currentResolution.refreshRateRatio.value:0}Hz " +
                      $"targetFrameRate {Application.targetFrameRate} vSync {QualitySettings.vSyncCount} " +
                      $"quality {QualitySettings.names[QualitySettings.GetQualityLevel()]}");
        }

        void OnDisable()
        {
            foreach (var r in _recorders) r.Dispose();
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;   // unscaled: the slow-mo must not hide slow frames
            if (_frames < _frameMs.Length) _frameMs[_frames] = dt * 1000f;
            _frames++;
            _elapsed += dt;

            for (int i = 0; i < Stats.Length; i++)
                if (_recorders[i].Valid) _sums[i] += _recorders[i].LastValue * Stats[i].scale;

            FrameTimingManager.CaptureFrameTimings();
            if (FrameTimingManager.GetLatestTimings(1, _timing) > 0)
            {
                _cpuMs += _timing[0].cpuFrameTime;
                _gpuMs += _timing[0].gpuFrameTime;
                _timed++;
            }

            if (_elapsed < Window) return;

            int n = Mathf.Min(_frames, _frameMs.Length);
            Array.Sort(_frameMs, 0, n);
            var line = new System.Text.StringBuilder(256);
            line.Append($"PERF fps {_frames / _elapsed:0.0} frameMs avg {_elapsed * 1000f / _frames:0.0} " +
                        $"p95 {_frameMs[(int)(n * 0.95f)]:0.0} max {_frameMs[n - 1]:0.0}");
            if (_timed > 0) line.Append($" cpu {_cpuMs / _timed:0.0} gpu {_gpuMs / _timed:0.0}");
            for (int i = 0; i < Stats.Length; i++)
            {
                line.Append($" {Stats[i].label} {_sums[i] / _frames:0.0}");
                _sums[i] = 0;
            }
            line.Append($" timeScale {Time.timeScale:0.00}");
            Debug.Log(line.ToString());

            _frames = _timed = 0;
            _elapsed = 0;
            _cpuMs = _gpuMs = 0;
        }
    }
}
#endif
