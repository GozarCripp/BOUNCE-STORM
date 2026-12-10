using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    // Balance pass, part 1: aimed shots can lead her, and a stage heats up as it goes.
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
    }
}
