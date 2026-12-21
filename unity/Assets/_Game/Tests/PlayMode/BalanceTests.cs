using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    // Balance pass. Part 1: aimed shots can lead her, and a stage heats up as it goes.
    // Part 2: side waves (crossers and swoopers) that reach the bottom centre.
    public class BalanceTests : StageTest
    {
        [UnityTest]
        public IEnumerator LeadTarget_AimsAheadOfHer_WhenSheMoves()
        {
            var hb = _session.Hitbox;
            var her = hb.Player.transform;
            Vector3 from = her.position + new Vector3(0f, 0f, 30f);
            for (int i = 0; i < 30; i++)
            {
                her.position += Vector3.right * 0.3f;      // 18 units/s to the right
                yield return null;
            }
            Assert.Greater(hb.Velocity.x, 5f, "her speed is tracked");
            Vector3 now = her.position;
            Assert.AreEqual(now, Enemy.LeadTarget(from, hb, 20f, 0f), "no lead: straight at her");
            Vector3 led = Enemy.LeadTarget(from, hb, 20f, 0.6f);
            Assert.Greater(led.x, now.x + 1f, "lead: ahead of her, the way she's moving");
            Assert.AreEqual(now.z, led.z, 0.5f);
        }

        [UnityTest]
        public IEnumerator Heat_SpeedsUpFireAndWaves_EasyLess()
        {
            float before = Difficulty.Heat;
            try
            {
                var arcade = Difficulty.For(false, 1);
                var easy = Difficulty.For(true, 1);
                Difficulty.Heat = 0f;
                Assert.AreEqual(arcade.FireRate, arcade.FireRateNow, 1e-4f, "cool at the start");
                Assert.AreEqual(arcade.WaveIntervalFrames, arcade.WaveIntervalNow, 1e-4f);
                Difficulty.Heat = 1f;
                Assert.Greater(arcade.FireRateNow, arcade.FireRate * 1.4f, "hot by the boss");
                Assert.Less(arcade.WaveIntervalNow, arcade.WaveIntervalFrames * 0.8f);
                Assert.Less(easy.FireRateNow / easy.FireRate, arcade.FireRateNow / arcade.FireRate, "Easy heats up less");
            }
            finally { Difficulty.Heat = before; }
            yield return null;
        }

        // Her shots off and her safe, so the saucer under test flies its whole path.
        void Quiet()
        {
            _session.Shooter.Firing = false;
            _session.Hitbox.Protect(999f);
            Time.timeScale = 4f;
        }

        [UnityTest]
        public IEnumerator Crosser_FliesAcrossAtItsHeight_AndLeavesTheOtherSide()
        {
            Quiet();
            var waves = _director.Waves;
            waves.SpawnCrossers(1, dir: -1, y: 500f);
            var e = waves.Active[0];
            Assert.AreEqual(EnemyPath.Cross, e.Path);
            Assert.Greater(e.BrowserPosition.x, Playfield.GameWidth, "starts past the right edge");
            float minX = float.MaxValue, minY = float.MaxValue, maxY = float.MinValue;
            float until = Time.realtimeSinceStartup + 6f;
            while (e.Alive && Time.realtimeSinceStartup < until)
            {
                var p = e.BrowserPosition;
                minX = Mathf.Min(minX, p.x); minY = Mathf.Min(minY, p.y); maxY = Mathf.Max(maxY, p.y);
                yield return null;
            }
            Assert.IsFalse(e.Alive, "left the screen and was released");
            Assert.Less(minX, 0f, "crossed to the left edge");
            Assert.AreEqual(500f, minY, 8f, "kept its height");
            Assert.AreEqual(500f, maxY, 8f, "kept its height");
        }

        [UnityTest]
        public IEnumerator Swooper_DipsToHerRow_InTheMiddle_ButNotOnEasy()
        {
            Quiet();
            var waves = _director.Waves;
            foreach (bool easy in new[] { false, true })
            {
                Difficulty.Set(easy, 1);
                waves.SpawnSwoopers(1, dir: 1);
                var e = waves.Active[waves.Active.Count - 1];
                float lowestY = 0f, lowestX = 0f;
                float until = Time.realtimeSinceStartup + 6f;
                while (e.Alive && Time.realtimeSinceStartup < until)
                {
                    var p = e.BrowserPosition;
                    if (p.y > lowestY) { lowestY = p.y; lowestX = p.x; }
                    yield return null;
                }
                Assert.IsFalse(e.Alive, "left the far side");
                Assert.AreEqual(Playfield.GameWidth / 2f, lowestX, 30f, "lowest in the middle");
                if (easy) Assert.Less(lowestY, 560f, "Easy: stays above her (she starts at y = 620)");
                else Assert.Greater(lowestY, 620f, "Arcade: down to her row");
            }
            Difficulty.Set(false, 1);
        }

        [UnityTest]
        public IEnumerator SideSaucers_NeverFirePointBlank()
        {
            Quiet();
            var waves = _director.Waves;
            var bullets = EnemyBullets.Instance;
            var hb = _session.Hitbox;
            float herX = (hb.transform.position.x + Playfield.Width * 0.5f) / Playfield.UnitsPerGamePixel;
            int shots = 0, close = 0;
            for (int pass = 0; pass < 4; pass++)       // one crosser at a time, so each shot is its own
            {
                waves.SpawnCrossers(1, dir: pass % 2 == 0 ? 1 : -1, y: 580f);
                var e = waves.Active[0];
                float until = Time.realtimeSinceStartup + 6f;
                while (e.Alive && Time.realtimeSinceStartup < until)
                {
                    int before = bullets.Count;
                    float x = e.BrowserPosition.x;
                    yield return null;
                    if (bullets.Count > before)
                    {
                        shots++;
                        if (Mathf.Abs(x - herX) < 80f) close++;
                    }
                }
            }
            Assert.Greater(shots, 0, "low crossers still fire");
            Assert.AreEqual(0, close, "but not while beside her");
        }
    }
}
