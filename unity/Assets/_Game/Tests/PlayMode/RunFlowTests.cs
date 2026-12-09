using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using BounceStorm.CameraRig;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    // Loads Stage.unity fresh for each test and turns the waves off, so nothing random hits her.
    public abstract class StageTest
    {
        const string StagePath = "Assets/_Game/Scenes/Stage.unity";

        protected GameSession _session;
        protected StageDirector _director;
        protected ReplayDirector _replay;

        [UnitySetUp]
        public IEnumerator LoadStage()
        {
#if UNITY_EDITOR
            yield return UnityEditor.SceneManagement.EditorSceneManager.LoadSceneAsyncInPlayMode(
                StagePath, new LoadSceneParameters(LoadSceneMode.Single));
#endif
            yield return null;
            _session = GameSession.Instance;
            _director = Object.FindAnyObjectByType<StageDirector>();
            _replay = ReplayDirector.Instance;
            Assert.NotNull(_session, "GameSession");
            Assert.NotNull(_director, "StageDirector");
            Assert.NotNull(_replay, "ReplayDirector");
            _director.enabled = false;
            _director.Waves.Spawning = false;
            _director.Waves.enabled = false;
            _director.Waves.ClearAll();
            EnemyBullets.Instance.ClearAll();
        }

        [UnityTearDown]
        public IEnumerator Reset()
        {
            Time.timeScale = 1f;
            yield return null;
        }
    }

    // The run flow: hit, death replay, respawn; a bomb that kills the boss; the high
    // score on pause.
    public class RunFlowTests : StageTest
    {
        [UnityTest]
        public IEnumerator Hit_WaitsForDeathReplay_ThenRespawns()
        {
            var hitbox = _session.Hitbox;
            yield return new WaitUntil(() => hitbox.CanBeHit);   // start-of-run safety
            int lives = _session.Lives;

            hitbox.TakeHit();
            Assert.AreEqual(GameSession.State.Dying, _session.Current);
            Assert.AreEqual(lives - 1, _session.Lives);
            Assert.IsTrue(_replay.Active);
            Assert.AreEqual(ReplayDirector.Kind.Death, _replay.CurrentKind);
            Assert.AreEqual(0, EnemyBullets.Instance.Count, "a hit clears every bullet");
            Assert.AreSame(hitbox, PlayerHitbox.Instance, "enemies keep aiming at her while she's down");

            // Her last volley keeps flying while she's down.
            var shot = FirstActiveShot();
            Assert.NotNull(shot, "a shot in flight");
            float z = shot.position.z;
            yield return null; yield return null;
            Assert.Greater(shot.position.z, z, "shots keep moving in the death replay");

            // Still down well past the browser's 70 frames: the replay decides.
            yield return new WaitForSecondsRealtime(2f);
            Assert.AreEqual(GameSession.State.Dying, _session.Current);

            yield return new WaitUntil(() => !_replay.Active);
            yield return null;
            Assert.AreEqual(GameSession.State.Playing, _session.Current);
            Assert.AreEqual(1f, Time.timeScale);
        }

        [UnityTest]
        public IEnumerator BombThatKillsBoss_KeepsBossReplay()
        {
            _session.Hitbox.Protect(999f);
            _director.SpawnBoss();
            var boss = _director.ActiveBoss;
            Assert.NotNull(boss);
            yield return new WaitUntil(() => boss.Target.Hittable);
            boss.Target.TakeDamage(boss.Target.Health - 1f);       // one bomb from the end

            Assert.IsTrue(_session.TryBomb());
            Assert.IsTrue(boss.Dead);
            Assert.IsTrue(_replay.Active);
            Assert.AreEqual(ReplayDirector.Kind.BossDefeat, _replay.CurrentKind);

            yield return new WaitForSecondsRealtime(1f);
            Assert.IsTrue(boss.gameObject.activeSelf, "she stays for her replay");
            Assert.AreEqual(ReplayDirector.Kind.BossDefeat, _replay.CurrentKind);

            yield return new WaitUntil(() => !_replay.Active);
            Assert.IsFalse(boss.gameObject.activeSelf, "she leaves when the replay ends");
            Assert.IsTrue(_director.StageClear);
        }

        [UnityTest]
        public IEnumerator Pause_SavesRecordScore()
        {
            string key = GameSession.HighScoreKeyFor(_session.Easy);
            bool had = PlayerPrefs.HasKey(key);
            string saved = PlayerPrefs.GetString(key, "0");
            try
            {
                PlayerPrefs.DeleteKey(key);
                _session.Hitbox.Protect(999f);
                var enemy = _director.Waves.Spawn(EnemyType.Saucer, 240f, 300f);
                enemy.Target.TakeDamage(999f);                     // a kill scores
                yield return null;
                long score = _session.Score.Score;
                Assert.Greater(score, 0);

                _session.SendMessage("OnApplicationPause", true);
                Assert.AreEqual(score, GameSession.LoadHighScore(_session.Easy));
            }
            finally
            {
                if (had) PlayerPrefs.SetString(key, saved); else PlayerPrefs.DeleteKey(key);
                PlayerPrefs.Save();
            }
        }

        static Transform FirstActiveShot()
        {
            var root = GameObject.Find("Player Shots");
            if (root == null) return null;
            foreach (Transform t in root.transform)
                if (t.gameObject.activeSelf) return t;
            return null;
        }
    }
}
