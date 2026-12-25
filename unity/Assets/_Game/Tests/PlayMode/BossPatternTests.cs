using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    public class BossPatternTests : StageTest
    {
        [TestCase(0, 1, 0)] [TestCase(1, 1, 1)] [TestCase(2, 1, 2)]   // Aqua-Zeta: the browser's rotation
        [TestCase(0, 2, 1)] [TestCase(1, 2, 2)] [TestCase(2, 2, 3)]   // Coco-Bomba ends on the coconut cannon
        [TestCase(0, 3, 2)] [TestCase(1, 3, 0)] [TestCase(2, 3, 4)]   // Lady Lifeguard ends on the lane ropes
        [TestCase(2, 4, 2)] [TestCase(2, 5, 3)]                       // the three bosses loop
        public void PatternFor_GivesBosses2And3TheirOwnLastPhase(int phase, int stage, int expected) =>
            Assert.AreEqual(expected, Boss.PatternFor(phase, stage));

        [TearDown]
        public void Reset() { Time.timeScale = 1f; Difficulty.Set(false, 1); }

        [UnityTest]
        public IEnumerator SignaturePatterns_FireWithoutFlooding([Values(2, 3)] int stage)
        {
            _session.Hitbox.Protect(999f);
            Difficulty.Set(false, stage);
            _director.SpawnBoss();
            var boss = _director.ActiveBoss;
            for (int i = 0; i < boss.Models.Length; i++)
                Assert.AreEqual(i == stage - 1, boss.Models[i].Root.activeSelf, $"only this stage's model shows (model {i + 1})");
            Assert.AreSame(boss.Models[stage - 1].Rider, boss.Rider);
            yield return new WaitUntil(() => boss.Target.Hittable);
            boss.Target.TakeDamage(boss.Target.MaxHealth * 0.8f);     // into the last phase
            yield return null;
            Assert.AreEqual(2, boss.Phase);

            Time.timeScale = 4f;
            yield return new WaitForSeconds(8f);
            Time.timeScale = 1f;
            int count = EnemyBullets.Instance.Count;
            Assert.Greater(count, 10, "the signature pattern fires");
            Assert.Less(count, EnemyBullets.Capacity / 2, "and doesn't flood the bullet pool");
        }
    }
}
