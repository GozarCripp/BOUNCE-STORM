using System;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // Her shot power: P items raise it a level at a time, up to MaxLevel (David: 10+ shot
    // variants, ending as a "bullet-hell maker"). Each level costs more than the last
    // (8, 10, 12 ... 24 P; 144 to max), so the top shots take a few stages to reach.
    // Losing a life costs LevelsLostOnDeath levels (David: one, maybe two later) and
    // scatters a few P where she fell: less than the lost level, so a death always costs.
    // The shot reads Level (shot upgrade levels item).
    public class PlayerPower : MonoBehaviour
    {
        public static PlayerPower Instance { get; private set; }

        public int MaxLevel = 10;
        public int FirstLevelCost = 8;         // P to go from level 1 to 2
        public int CostStep = 2;               // each further level costs this many more
        public int LevelsLostOnDeath = 1;
        [Tooltip("P scattered on death, as a share of the lost level's cost (below 1: can't win it back).")]
        [Range(0f, 0.95f)] public float ScatterShare = 0.4f;

        public int Level { get; private set; } = 1;
        public int Power { get; private set; }                       // P towards the next level
        public bool IsMax => Level >= MaxLevel;
        public int NextCost => Cost(Level);
        public float LevelProgress => IsMax ? 1f : Power / (float)NextCost;

        public event Action<int> LevelChanged;                       // new level

        // P needed to go from `level` to the next.
        public int Cost(int level) => FirstLevelCost + CostStep * (level - 1);

        void OnEnable() => Instance = this;
        void OnDisable() { if (Instance == this) Instance = null; }

        // Returns false at max power (the caller pays points instead).
        public bool Add(int items = 1)
        {
            if (IsMax) return false;
            int before = Level;
            Power += items;
            while (!IsMax && Power >= NextCost) { Power -= NextCost; Level++; }
            if (IsMax) Power = 0;
            if (Level != before) LevelChanged?.Invoke(Level);
            return true;
        }

        // Drops LevelsLostOnDeath levels (to the start of the lower level) and returns how
        // many P to scatter.
        public int LoseOnDeath()
        {
            int before = Level;
            Level = Mathf.Max(1, Level - LevelsLostOnDeath);
            Power = 0;
            if (Level != before) LevelChanged?.Invoke(Level);
            return before > 1 ? Mathf.FloorToInt(Cost(Level) * ScatterShare) : 0;
        }

        public void ResetRun()
        {
            int before = Level;
            Level = 1;
            Power = 0;
            if (Level != before) LevelChanged?.Invoke(Level);
        }
    }
}
