using System;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

/// <summary>
/// Profiling build for the phone: a development APK (PerfLog on, Unity Profiler can attach).
/// Run: unity build . --target Android --execute-method DevBuild.Android --output Builds/BounceStorm-dev.apk
/// </summary>
public static class DevBuild
{
    public static void Android()
    {
        string output = "Builds/BounceStorm-dev.apk";
        string[] args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-buildOutput");
        if (i >= 0 && i + 1 < args.Length) output = args[i + 1];

        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = EditorBuildSettings.scenes is { Length: > 0 } s ? Array.ConvertAll(s, x => x.path) : null,
            locationPathName = output,
            target = BuildTarget.Android,
            options = BuildOptions.Development | BuildOptions.ConnectWithProfiler,
        });
        Debug.Log($"DevBuild: {report.summary.result}, {report.summary.totalSize / (1024 * 1024)} MB at {output}");
        if (Application.isBatchMode) EditorApplication.Exit(report.summary.result == BuildResult.Succeeded ? 0 : 1);
    }
}
