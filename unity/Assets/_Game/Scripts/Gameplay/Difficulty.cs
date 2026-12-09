using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Difficulty knobs from the browser version, by mode and stage:
    //   BulletSpeed (BS) = (Easy 0.72 : 1) * (1 + 0.07 * min(stage-1, 6))
    //   FireRate    (D)  = (Easy 0.65 : 1) * (1 + 0.06 * min(stage-1, 6))
    //   WaveInterval     = (Easy 130 : 95) / (1 + 0.05 * (stage-1)) frames
    // The chosen mode is saved on the device and applies from the next run.
    public struct Difficulty
    {
        public bool Easy;
        public int Stage;
        public float BulletSpeed, FireRate, WaveIntervalFrames;

        public static Difficulty Current { get; private set; } = For(false, 1);

        public static Difficulty For(bool easy, int stage)
        {
            int s = Mathf.Max(1, stage);
            return new Difficulty
            {
                Easy = easy,
                Stage = s,
                BulletSpeed = (easy ? 0.72f : 1f) * (1f + 0.07f * Mathf.Min(s - 1, 6)),
                FireRate = (easy ? 0.65f : 1f) * (1f + 0.06f * Mathf.Min(s - 1, 6)),
                WaveIntervalFrames = (easy ? 130f : 95f) / (1f + 0.05f * (s - 1)),
            };
        }

        public const string ModeKey = "BounceStorm.Mode";   // "easy" or "arcade"

        public static bool LoadEasy() => UnityEngine.PlayerPrefs.GetString(ModeKey, "arcade") == "easy";

        public static void SaveMode(bool easy)
        {
            UnityEngine.PlayerPrefs.SetString(ModeKey, easy ? "easy" : "arcade");
            UnityEngine.PlayerPrefs.Save();
        }

        public static void Set(bool easy, int stage)
        {
            Current = For(easy, stage);
            if (EnemyBullets.Instance != null) EnemyBullets.Instance.SpeedScale = Current.BulletSpeed;
        }
    }
}
