using System.Collections;
using System.Reflection;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using BounceStorm.Gameplay;

namespace BounceStorm.Tests
{
    // Balance probe (David's play-test: camping in the middle and wiggling beats the waves).
    // A bot holds her near the bottom centre through stage 1's waves and logs how long she
    // lasts before the first hit:
    //   Wiggler  wiggles side to side and never looks at anything.
    //   Camper   stays near the bottom centre but steps away from bullets and enemies it
    //            sees coming (a casual player). If it survives the waves, they're too easy.
    // Grazes per second (bullets passing close) show how busy it gets around her, and the
    // camper's average distance from the bottom centre shows how far the waves push it out.
    // The camper runs twice: with the browser's waves (SideWaves off) and with the new mix.
    // Explicit: run it by name when tuning; it takes a minute or two.
    [Explicit("Balance measurement, run by hand")]
    public class BalanceProbe
    {
        const string StagePath = "Assets/_Game/Scenes/Stage.unity";
        const int Runs = 10;
        const float Speedup = 3f;
        static float WavesSeconds => 1700f / Playfield.FrameRate;   // StageDirector.BossAfterFrames

        [UnityTest]
        public IEnumerator Wiggler_SecondsToFirstHit() => Measure("Wiggler", Wiggle, true);

        [UnityTest]
        public IEnumerator Camper_BrowserWaves() => Measure("Camper, browser waves", Dodge, false);

        [UnityTest]
        public IEnumerator Camper_SideWaves() => Measure("Camper, side waves", Dodge, true);

        delegate Vector3 Bot(Vector3 her, Vector3 home, float t, float dt);

        IEnumerator Measure(string name, Bot bot, bool sideWaves)
        {
            float sum = 0f; int untouched = 0, grazes = 0; float played = 0f, pushed = 0f;
            for (int run = 0; run < Runs; run++)
            {
#if UNITY_EDITOR
                yield return UnityEditor.SceneManagement.EditorSceneManager.LoadSceneAsyncInPlayMode(
                    StagePath, new LoadSceneParameters(LoadSceneMode.Single));
#endif
                yield return null;
                Random.InitState(1000 + run);
                Difficulty.Set(false, 1);
                Object.FindAnyObjectByType<WaveSpawner>().SideWaves = sideWaves;
                var hitbox = PlayerHitbox.Instance;
                var player = hitbox.Player;
                bool hit = false;
                hitbox.Hit += () => hit = true;
                int runGrazes = 0;
                EnemyBullets.Instance.Grazed += _ => runGrazes++;
                Time.timeScale = Speedup;

                float t = 0f;
                Vector3 home = player.transform.position;
                while (!hit && t < WavesSeconds)
                {
                    float dt = Time.deltaTime;
                    t += dt;
                    player.transform.position = player.ClampToView(bot(player.transform.position, home, t, dt));
                    pushed += (player.transform.position - home).magnitude * dt;
                    yield return null;
                }
                Time.timeScale = 1f;
                float lasted = hit ? t : WavesSeconds;
                sum += lasted; played += lasted; grazes += runGrazes;
                if (!hit) untouched++;
                Debug.Log($"[BalanceProbe] {name} run {run}: {(hit ? $"hit after {t:F1} s" : $"no hit in {WavesSeconds:F0} s of waves")}, {runGrazes} grazes");
            }
            string summary = $"{name}: mean {sum / Runs:F1} s to first hit, {untouched}/{Runs} runs untouched, " +
                             $"{grazes / played:F2} grazes per second, {pushed / played:F1} units from the middle on average";
            Debug.Log("[BalanceProbe] " + summary);
            Assert.Pass(summary);
        }

        // 3 units each way, a full swing every 0.8 s.
        static Vector3 Wiggle(Vector3 her, Vector3 home, float t, float dt) =>
            home + Vector3.right * (Mathf.Sin(t * Mathf.PI * 2f / 0.8f) * 3f);

        // Tries nine moves (stay, or full keyboard speed in eight directions) and takes the
        // one whose next half second looks safest, with a pull back to the bottom centre.
        static readonly FieldInfo PosField = typeof(EnemyBullets).GetField("_pos", BindingFlags.NonPublic | BindingFlags.Instance);
        static readonly FieldInfo VelField = typeof(EnemyBullets).GetField("_vel", BindingFlags.NonPublic | BindingFlags.Instance);

        static Vector3 Dodge(Vector3 her, Vector3 home, float t, float dt)
        {
            var bullets = EnemyBullets.Instance;
            var pos = (Vector2[])PosField.GetValue(bullets);
            var vel = (Vector2[])VelField.GetValue(bullets);
            var waves = Object.FindAnyObjectByType<WaveSpawner>();
            float step = Playfield.Speed(5f) * dt;

            Vector3 best = her; float bestDanger = float.MaxValue;
            for (int d = 0; d < 9; d++)
            {
                Vector3 c = her;
                if (d > 0)
                {
                    float a = (d - 1) * Mathf.PI / 4f;
                    c += new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * step;
                }
                var c2 = new Vector2(c.x, c.z);
                float danger = (c - home).magnitude * 0.05f;          // likes the middle
                for (int i = 0; i < bullets.Count; i++)
                {
                    if ((pos[i] - c2).sqrMagnitude > 225f) continue;   // only the next 15 units
                    for (float k = 0f; k <= 0.5f; k += 0.1f)
                    {
                        float dist = (pos[i] + vel[i] * k - c2).magnitude;
                        danger += Mathf.Exp(-dist / 0.8f) * (1.2f - k);
                    }
                }
                if (waves != null)
                    foreach (var e in waves.Active)
                    {
                        if (!e.Alive) continue;
                        float dist = new Vector2(e.transform.position.x - c.x, e.transform.position.z - c.z).magnitude;
                        danger += Mathf.Exp(-dist / 2f) * 2f;
                    }
                if (danger < bestDanger) { bestDanger = danger; best = c; }
            }
            return best;
        }
    }
}
