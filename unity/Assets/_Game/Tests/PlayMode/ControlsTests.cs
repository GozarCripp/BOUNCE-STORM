using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.CameraRig;
using BounceStorm.Gameplay;
using BounceStorm.UI;

namespace BounceStorm.Tests
{
    // The phone controls: safe area, bomb and pause buttons, taps on buttons vs the sea.
    public class ControlsTests : StageTest
    {
        [Test]
        public void SafeArea_AnchorsMatchNotchedPhone()
        {
            // 1179 x 2556 with a 177 px notch strip and a 102 px home bar.
            SafeAreaFitter.Anchors(new Rect(0, 102, 1179, 2556 - 279), new Vector2(1179, 2556), out var min, out var max);
            Assert.AreEqual(0f, min.x, 1e-5f);
            Assert.AreEqual(102f / 2556f, min.y, 1e-5f);
            Assert.AreEqual(1f, max.x, 1e-5f);
            Assert.AreEqual(1f - 177f / 2556f, max.y, 1e-5f);
        }

        [UnityTest]
        public IEnumerator BombButton_FiresABomb()
        {
            _session.Hitbox.Protect(999f);
            yield return null;
            var controls = Object.FindAnyObjectByType<PlayControls>();
            int bombs = _session.Bombs;
            controls.BombButton.onClick.Invoke();
            Assert.AreEqual(bombs - 1, _session.Bombs);
            Assert.AreEqual(ReplayDirector.Kind.Bomb, _replay.CurrentKind);
            yield return null;
            Assert.Less(controls.BombGroup.alpha, 1f, "dims during the bomb replay");
        }

        [UnityTest]
        public IEnumerator Pause_FreezesReplay_ThenResumesItsSpeed()
        {
            _session.Hitbox.Protect(999f);
            Assert.IsTrue(_session.TryBomb());
            yield return new WaitForSecondsRealtime(0.5f);
            float speed = Time.timeScale;
            _session.SetPaused(true);
            float u = _replay.Progress;
            Assert.AreEqual(0f, Time.timeScale);
            Assert.IsFalse(_session.TryBomb(), "no bomb while paused");

            yield return new WaitForSecondsRealtime(1f);
            Assert.AreEqual(u, _replay.Progress, "the replay waits");

            _session.SetPaused(false);
            Assert.AreEqual(speed, Time.timeScale);
            yield return null; yield return null;
            Assert.Greater(_replay.Progress, u);
        }

        [UnityTest]
        public IEnumerator TapOnButton_IsUi_TapOnSea_IsNot()
        {
            yield return null;
            var controls = Object.FindAnyObjectByType<PlayControls>();
            var corners = new Vector3[4];
            ((RectTransform)controls.BombButton.transform).GetWorldCorners(corners);
            Assert.IsTrue(PointerUi.IsOverUi((corners[0] + corners[2]) * 0.5f), "bomb button");
            Assert.IsFalse(PointerUi.IsOverUi(new Vector2(Screen.width * 0.3f, Screen.height * 0.5f)), "open sea steers her");
            Assert.IsFalse(PointerUi.IsOverUi(new Vector2(40f, Screen.height - 30f)), "the score doesn't block a drag");
        }
    }
}
