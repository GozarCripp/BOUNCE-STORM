using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Gameplay
{
    // How a player shot flies (and which look it uses).
    public enum ShotKind
    {
        Straight = 0,   // aqua: fans, side lasers and focus lanes
        Wave = 1,       // yellow: snakes left and right as it flies
        Seek = 2,       // pink: curves into the nearest enemy
        Spiral = 3,     // violet: the level-10 storm, sprayed all around her
    }

    // One gun: fires one shot every `Every` volleys.
    public struct Emitter
    {
        public ShotKind Kind;
        public float Angle;      // radians from straight ahead (+ = right)
        public float OffsetX;    // world units sideways from the muzzle
        public float Speed;      // world units per second
        public float Damage;
        public int Every;        // 1 = every volley
        public float Spin;       // radians added per volley (spiral arms)
        public float Phase;      // wave: start phase (pi mirrors a pair)
    }

    // The ten shot levels (David: 10+ variants, ending as a "bullet-hell maker").
    // Each level keeps the layers below and widens or adds one:
    //   1 3-way fan · 2 5-way · 3 + side lasers · 4 7-way · 5 + yellow waves · 6 9-way
    //   7 + pink seekers · 8 11-way, 4 lasers, faster seekers · 9 13-way, 4 waves, 4 seekers
    //   10 + a rotating 6-arm violet spiral all around her.
    // Damage per volley grows about 4x from level 1 to 10 (spread 3.6 -> ~14, focus 4 -> ~16);
    // much of the spread misses a single target, so the growth is mostly coverage and show.
    public static class ShotLevels
    {
        public const int Count = 10;
        static readonly float Base = Playfield.Speed(15f);    // 90 units/s, browser spread speed
        static readonly float FocusBase = Playfield.Speed(16f);

        static Emitter[][] _spread, _focus;

        public static Emitter[] Spread(int level) => (_spread ??= Build(false))[Clamp(level)];
        public static Emitter[] Focus(int level) => (_focus ??= Build(true))[Clamp(level)];

        static int Clamp(int level) => Mathf.Clamp(level, 1, Count) - 1;

        static Emitter[][] Build(bool focus)
        {
            var levels = new Emitter[Count][];
            for (int lv = 1; lv <= Count; lv++)
            {
                var e = new List<Emitter>();
                if (focus) FocusLanes(e, lv);
                else
                {
                    int[] fan = { 3, 5, 5, 7, 7, 9, 9, 11, 13, 13 };
                    float[] half = { 0.16f, 0.30f, 0.30f, 0.42f, 0.42f, 0.50f, 0.50f, 0.60f, 0.70f, 0.70f };
                    float[] dmg = { 1.2f, 0.85f, 0.8f, 0.65f, 0.65f, 0.55f, 0.55f, 0.5f, 0.45f, 0.45f };
                    Fan(e, fan[lv - 1], half[lv - 1], dmg[lv - 1]);
                    if (lv >= 3) Lasers(e, lv >= 8 ? 4 : 2, 0.5f);
                }
                if (lv >= 5) Waves(e, lv >= 9 ? 4 : 2, 0.8f);
                if (lv >= 7) Seekers(e, lv >= 9 ? 4 : 2, 1.2f, lv >= 8 ? 2 : 3);
                if (lv >= 10) Storm(e, 6, 0.35f);
                levels[lv - 1] = e.ToArray();
            }
            return levels;
        }

        static void Fan(List<Emitter> e, int n, float half, float damage)
        {
            for (int i = 0; i < n; i++)
            {
                float a = n == 1 ? 0f : Mathf.Lerp(-half, half, i / (float)(n - 1));
                e.Add(new Emitter { Kind = ShotKind.Straight, Angle = a, Speed = Base, Damage = damage, Every = 1 });
            }
        }

        // Straight lasers from her sides (pairs at 1.6 and 2.6 units out).
        static void Lasers(List<Emitter> e, int n, float damage)
        {
            for (int i = 0; i < n; i++)
            {
                float side = (i % 2 == 0 ? -1f : 1f) * (1.6f + (i / 2) * 1.0f);
                e.Add(new Emitter { Kind = ShotKind.Straight, OffsetX = side, Speed = Base * 1.1f, Damage = damage, Every = 1 });
            }
        }

        // Mirrored pairs of wave shots, every other volley.
        static void Waves(List<Emitter> e, int n, float damage)
        {
            for (int i = 0; i < n; i++)
                e.Add(new Emitter
                {
                    Kind = ShotKind.Wave, OffsetX = (i / 2) * 0.8f * (i % 2 == 0 ? -1f : 1f),
                    Angle = (i / 2) * 0.12f * (i % 2 == 0 ? -1f : 1f),
                    Speed = Base * 0.85f, Damage = damage, Every = 2, Phase = i % 2 == 0 ? 0f : Mathf.PI,
                });
        }

        // Seekers launch out to the sides, then curve in.
        static void Seekers(List<Emitter> e, int n, float damage, int every)
        {
            for (int i = 0; i < n; i++)
            {
                float side = i % 2 == 0 ? -1f : 1f;
                e.Add(new Emitter
                {
                    Kind = ShotKind.Seek, Angle = side * (0.9f + (i / 2) * 0.5f), OffsetX = side * 0.8f,
                    Speed = Base * 0.8f, Damage = damage, Every = every,
                });
            }
        }

        // The storm: arms sprayed evenly all around her, turning a little every volley.
        static void Storm(List<Emitter> e, int arms, float damage)
        {
            for (int i = 0; i < arms; i++)
                e.Add(new Emitter
                {
                    Kind = ShotKind.Spiral, Angle = i * Mathf.PI * 2f / arms,
                    Speed = Base * 0.7f, Damage = damage, Every = 1, Spin = 0.23f,
                });
        }

        // Focus: parallel lanes, more as she levels (2 to 6); total damage grows 4 -> ~13.
        static void FocusLanes(List<Emitter> e, int lv)
        {
            int[] lanes = { 2, 2, 3, 3, 4, 4, 4, 5, 5, 6 };
            int n = lanes[lv - 1];
            float total = 4f * (1f + 0.25f * (lv - 1));
            for (int i = 0; i < n; i++)
            {
                float x = (i - (n - 1) * 0.5f) * 1.2f;
                e.Add(new Emitter { Kind = ShotKind.Straight, OffsetX = x, Speed = FocusBase, Damage = total / n, Every = 1 });
            }
        }
    }
}
