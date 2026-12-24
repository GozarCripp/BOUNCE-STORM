using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;
using BounceStorm.UI;

namespace BounceStorm.Tests
{
    public class CombatSoundsTests : StageTest
    {
        [UnityTest]
        public IEnumerator ShotHit_And_PlayerHit_EachPlayASound()
        {
            var sounds = Object.FindAnyObjectByType<CombatSounds>();
            Assert.NotNull(sounds, "CombatSounds adds itself to the stage");
            Assert.AreEqual(1, Object.FindObjectsByType<CombatSounds>(FindObjectsSortMode.None).Length, "only one");

            var target = new GameObject("Target").AddComponent<ShotTarget>();
            int before = sounds.Played;
            target.TakeDamage(0.1f);
            Assert.AreEqual(before + 1, sounds.Played, "a shot landing ticks");
            target.TakeDamage(0.1f);
            Assert.AreEqual(before + 1, sounds.Played, "hits in the same instant share one tick");
            Object.Destroy(target.gameObject);

            var hitbox = _session.Hitbox;
            yield return new WaitUntil(() => hitbox.CanBeHit);
            before = sounds.Played;
            hitbox.TakeHit();
            Assert.AreEqual(before + 1, sounds.Played, "being hit sounds");
        }
    }
}
