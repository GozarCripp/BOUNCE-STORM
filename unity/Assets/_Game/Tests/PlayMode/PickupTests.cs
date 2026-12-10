using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    // Power-up drops: what enemies drop, picking items up, power levels and the death cost.
    public class PickupTests : StageTest
    {
        Pickups _pickups;
        PlayerPower _power;

        [UnitySetUp]
        public IEnumerator FindPickups()
        {
            _pickups = Pickups.Instance;
            _power = PlayerPower.Instance;
            Assert.NotNull(_pickups, "Pickups");
            Assert.NotNull(_power, "PlayerPower");
            _session.Hitbox.Protect(999f);
            yield return null;
        }

        [Test]
        public void Levels_CostMoreEachTime_UpToTen()
        {
            Assert.AreEqual(1, _power.Level);
            _power.Add(7);
            Assert.AreEqual(1, _power.Level);
            _power.Add(1);                                  // 8 P: level 2
            Assert.AreEqual(2, _power.Level);
            Assert.AreEqual(10, _power.NextCost);
            _power.Add(1000);
            Assert.AreEqual(10, _power.Level);
            Assert.IsFalse(_power.Add(1), "full power: P pays points instead");
        }

        [Test]
        public void Death_LosesALevel_ScattersLessThanItsCost()
        {
            _power.Add(8 + 10 + 12);                        // level 4
            Assert.AreEqual(4, _power.Level);
            int scatter = _power.LoseOnDeath();
            Assert.AreEqual(3, _power.Level);
            Assert.Greater(scatter, 0);
            Assert.Less(scatter, _power.Cost(3), "can't win the level back");
        }

        [UnityTest]
        public IEnumerator Kill_DropsItems_ThatFlyToHerAndCount()
        {
            var her = _session.Player.transform.position;
            var e = _director.Waves.Spawn(EnemyType.Flamingo, 240f, 560f);   // just above her
            e.Target.TakeDamage(999f);
            Assert.GreaterOrEqual(_pickups.ActiveCount, 5, "3 gems + 2 P");
            long score = _session.Score.Score;
            yield return new WaitForSeconds(3f);
            Assert.AreEqual(0, _pickups.ActiveCount);
            Assert.GreaterOrEqual(_pickups.Collected, 5);
            Assert.Greater(_session.Score.Score, score, "gems score");
            Assert.AreEqual(2, _power.Power, "2 P collected");
        }

        [UnityTest]
        public IEnumerator BombItem_GivesABomb()
        {
            int bombs = _session.Bombs;
            _pickups.Drop(PickupKind.Bomb, _session.Player.transform.position, 1);
            yield return new WaitForSeconds(1f);
            Assert.AreEqual(bombs + 1, _session.Bombs);
        }

        [UnityTest]
        public IEnumerator Bomb_PullsEveryItemOnScreen()
        {
            _pickups.Drop(PickupKind.Gem, Playfield.FromBrowser(400f, 150f, 3f), 6);
            _pickups.Drop(PickupKind.Gem, Playfield.FromBrowser(80f, 150f, 3f), 6);
            Assert.IsTrue(_session.TryBomb());
            yield return new WaitForSecondsRealtime(3f);
            Assert.AreEqual(0, _pickups.ActiveCount);
        }

        [UnityTest]
        public IEnumerator Hit_CostsALevel_AndScattersP()
        {
            _power.Add(8 + 10);                             // level 3
            var hitbox = _session.Hitbox;
            hitbox.GetType().GetProperty("Invulnerable").SetValue(hitbox, 0f);
            hitbox.TakeHit();
            Assert.AreEqual(2, _power.Level);
            Assert.Greater(_pickups.ActiveCount, 0, "P scattered where she fell");
            yield return null;
        }
    }
}
