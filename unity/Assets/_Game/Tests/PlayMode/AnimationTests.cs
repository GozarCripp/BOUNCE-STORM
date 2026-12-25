using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    public class AnimationTests : StageTest
    {
        static bool In(Animator a, string state) => a.GetCurrentAnimatorStateInfo(0).IsName(state) || a.GetNextAnimatorStateInfo(0).IsName(state);

        // The replay's hit-stop and slow motion hold the Animator back, so give it real time.
        static IEnumerator Reaches(Animator a, string state)
        {
            float until = Time.realtimeSinceStartup + 4f;
            while (!In(a, state) && Time.realtimeSinceStartup < until) yield return null;
        }

        [UnityTest]
        public IEnumerator Boss_PlaysIntroThenIdle_AndDefeatWhenBeaten([Values(1, 2, 3)] int stage)
        {
            _session.Hitbox.Protect(999f);
            Difficulty.Set(false, stage);
            _director.SpawnBoss();
            var boss = _director.ActiveBoss;
            var anim = boss.Models[stage - 1].Root.GetComponentInChildren<Animator>();
            yield return null;
            Assert.IsTrue(In(anim, "Intro"), "she arrives in her intro pose");

            Time.timeScale = 4f;
            yield return new WaitUntil(() => boss.Target.Hittable);
            yield return new WaitForSeconds(2f);
            Assert.IsTrue(In(anim, "Idle"), "then settles into idle");

            boss.Target.TakeDamage(boss.Target.Health + 1f);
            yield return Reaches(anim, "Defeat");
            Assert.IsTrue(In(anim, "Defeat"), "and plays her defeat");
        }

        [UnityTest]
        public IEnumerator Player_FlinchesWhenSheLosesALife()
        {
            var anim = _session.Player.GetComponentInChildren<Animator>();
            Assert.NotNull(anim, "the player model is in the stage");
            yield return null;
            Assert.IsTrue(In(anim, "Move"));
            yield return new WaitUntil(() => _session.Hitbox.CanBeHit);   // past her starting shield
            int lives = _session.Lives;
            _session.Hitbox.TakeHit();
            Assert.AreEqual(lives - 1, _session.Lives, "the hit counted");
            yield return Reaches(anim, "Hit");
            Assert.IsTrue(In(anim, "Hit"));
        }

        [TearDown]
        public void Reset() { Time.timeScale = 1f; Difficulty.Set(false, 1); }
    }
}
