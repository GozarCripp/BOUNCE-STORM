using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    // The ten shot levels: each one fires more, her power picks the level, seekers find enemies.
    public class ShotLevelTests : StageTest
    {
        PlayerShooter _shooter;

        [UnitySetUp]
        public IEnumerator FindShooter()
        {
            _shooter = Object.FindAnyObjectByType<PlayerShooter>();
            Assert.NotNull(_shooter, "PlayerShooter");
            _session.Hitbox.Protect(999f);
            yield return null;
        }

        static float VolleyDamage(Emitter[] guns)
        {
            float d = 0f;
            foreach (var g in guns) d += g.Damage / g.Every;
            return d;
        }

        [Test]
        public void EachLevel_FiresMore_AndLevelOneIsTheBrowserShot()
        {
            Assert.AreEqual(3, ShotLevels.Spread(1).Length, "browser 3-way");
            Assert.AreEqual(2, ShotLevels.Focus(1).Length, "browser focus pair");
            for (int lv = 2; lv <= ShotLevels.Count; lv++)
            {
                Assert.Greater(VolleyDamage(ShotLevels.Spread(lv)), VolleyDamage(ShotLevels.Spread(lv - 1)), "spread " + lv);
                Assert.Greater(VolleyDamage(ShotLevels.Focus(lv)), VolleyDamage(ShotLevels.Focus(lv - 1)), "focus " + lv);
                Assert.GreaterOrEqual(ShotLevels.Spread(lv).Length, ShotLevels.Spread(lv - 1).Length, "spread count " + lv);
            }
            float growth = VolleyDamage(ShotLevels.Spread(10)) / VolleyDamage(ShotLevels.Spread(1));
            Assert.That(growth, Is.InRange(3f, 5f), "level 10 about 4x level 1");
        }

        [Test]
        public void Level_FollowsHerPower()
        {
            _shooter.LevelOverride = 0;
            var power = PlayerPower.Instance;
            Assert.AreEqual(1, _shooter.Level);
            power.Add(8 + 10);
            Assert.AreEqual(3, _shooter.Level);
        }

        [UnityTest]
        public IEnumerator Seekers_HitAnEnemyOffToTheSide()
        {
            yield return SideEnemyDamage(1);
            Assert.AreEqual(0f, _lastDamage, "level 1 fan can't reach it");
            yield return SideEnemyDamage(7);
            Assert.Greater(_lastDamage, 0f, "level 7 seekers curve into it");
        }

        float _lastDamage;

        IEnumerator SideEnemyDamage(int level)
        {
            _director.Waves.ClearAll();
            _session.Player.transform.position = Playfield.FromBrowser(400f, 620f, 0f);
            _shooter.LevelOverride = level;
            var e = _director.Waves.Spawn(EnemyType.Flamingo, 40f, 560f);
            e.enabled = false;                               // hold still, don't shoot
            _lastDamage = 0f;
            e.Target.Damaged += (t, d) => _lastDamage += d;
            yield return new WaitForSeconds(2f);
            _shooter.LevelOverride = 0;
        }

        [UnityTest]
        public IEnumerator Level10_Storm_StaysUnderTheShotCap()
        {
            _shooter.LevelOverride = 10;
            yield return new WaitForSeconds(3f);
            Assert.Greater(_shooter.ActiveCount, 150, "a real storm");
            Assert.LessOrEqual(_shooter.ActiveCount, _shooter.MaxShots);
            _shooter.LevelOverride = 0;
        }
    }
}
