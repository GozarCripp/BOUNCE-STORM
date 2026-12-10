using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;
using BounceStorm.UI;

namespace BounceStorm.Tests
{
    // Power-up feedback: the meter, the level-up and power-down moments, pickup sounds.
    public class PowerFeedbackTests : StageTest
    {
        PowerFeedback _fb;
        PlayerPower _power;

        [UnitySetUp]
        public IEnumerator FindFeedback()
        {
            _fb = Object.FindAnyObjectByType<PowerFeedback>();
            _power = PlayerPower.Instance;
            Assert.NotNull(_fb, "PowerFeedback");
            _session.Hitbox.Protect(999f);
            yield return null;
        }

        [UnityTest]
        public IEnumerator LevelUp_ShowsPopup_PlaysChime_UpdatesMeter()
        {
            _power.Add(8);
            Assert.AreEqual("POWER UP · LV 2", _fb.PopupText);
            Assert.IsTrue(_fb.Audio.isPlaying, "chime");
            Assert.IsTrue(_fb.Ring.Playing, "ring");
            yield return null;
            Assert.AreEqual("POWER LV 2", _fb.Label.text);
            yield return new WaitForSecondsRealtime(_fb.PopupTime + 0.1f);
            Assert.IsFalse(_fb.Popup.gameObject.activeSelf, "popup gone");
        }

        [UnityTest]
        public IEnumerator MaxLevel_ShowsMaxPower()
        {
            _power.Add(1000);
            Assert.AreEqual("MAX POWER!", _fb.PopupText);
            yield return null;
            Assert.AreEqual("POWER MAX", _fb.Label.text);
        }

        [UnityTest]
        public IEnumerator Death_ShowsPowerDown()
        {
            _power.Add(8 + 10);
            yield return null;
            _power.LoseOnDeath();
            Assert.AreEqual("POWER DOWN", _fb.PopupText);
            yield return null;
            Assert.AreEqual("POWER LV 2", _fb.Label.text);
        }

        [UnityTest]
        public IEnumerator PickingUpP_Blips_AndFillsTheBar()
        {
            Pickups.Instance.Drop(PickupKind.Power, _session.Player.transform.position, 3);
            float fill0 = _fb.BarFill.anchorMax.x;
            bool blipped = false;
            for (float t = 0f; t < 1.5f; t += Time.unscaledDeltaTime)
            {
                blipped |= _fb.Audio.isPlaying;
                yield return null;
            }
            Assert.IsTrue(blipped, "pickup blip");
            Assert.Greater(_fb.BarFill.anchorMax.x, fill0, "bar fills");
        }

        [UnityTest]
        public IEnumerator NewRun_StartsQuietly()
        {
            yield return null;
            Assert.IsFalse(_fb.Popup.gameObject.activeSelf, "no popup at the start of a run");
            Assert.AreEqual("POWER LV 1", _fb.Label.text);
        }
    }
}
