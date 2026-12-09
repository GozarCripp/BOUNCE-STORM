using UnityEngine;
using UnityEngine.Rendering;

namespace BounceStorm.Art
{
    public enum StageLookId { Day, Sunset, Night }

    // Applies one of the day / sunset / night looks from the Palette to the
    // sun, ambient light, fog, sky and water. Lives on the scene's "Stage Look" object.
    // In play, the look follows the stage like the browser: (stage - 1) % 3,
    // so stage 1 is day, 2 sunset, 3 night, 4 day again.
    [ExecuteAlways]
    public class StageLookApplier : MonoBehaviour
    {
        public StageLookId Look = StageLookId.Day;
        public Light Sun;
        public Material SkyMaterial;
        public Material WaterMaterial;
        public BounceStorm.Gameplay.StageDirector Director;
        [Tooltip("Fog fades in between these distances, like the browser version (150 to 330).")]
        public Vector2 FogRange = new Vector2(150f, 330f);

        static readonly int TopColor = Shader.PropertyToID("_TopColor");
        static readonly int HorizonColor = Shader.PropertyToID("_HorizonColor");
        static readonly int SunColor = Shader.PropertyToID("_SunColor");
        static readonly int SunDirection = Shader.PropertyToID("_SunDirection");
        static readonly int CloudColor = Shader.PropertyToID("_CloudColor");
        static readonly int ExposureId = Shader.PropertyToID("_BS_Exposure");

        public static Palette.StageLook Get(StageLookId id) => id switch
        {
            StageLookId.Sunset => Palette.Sunset,
            StageLookId.Night => Palette.Night,
            _ => Palette.Day,
        };

        void OnEnable() => Apply();

        void Update()
        {
            if (!Application.isPlaying || Director == null) return;
            var want = (StageLookId)((Director.Stage - 1) % 3);
            if (want != Look) { Look = want; Apply(); }
        }
        void OnValidate() => Apply();

        public void Apply()
        {
            var look = Get(Look);

            if (Sun != null)
            {
                Sun.color = look.Sun;
                Sun.intensity = look.SunIntensity;
                Sun.transform.rotation = Quaternion.LookRotation(look.SunDirection.normalized, Vector3.up);
            }

            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = look.AmbientSky * look.AmbientIntensity;
            RenderSettings.ambientEquatorColor = Color.Lerp(look.AmbientSky, look.AmbientGround, 0.5f) * look.AmbientIntensity;
            RenderSettings.ambientGroundColor = look.AmbientGround * look.AmbientIntensity;
            // Write the probe directly so shaders see the gradient at once,
            // without waiting for a lighting bake.
            var sh = new SphericalHarmonicsL2();
            sh.AddAmbientLight(RenderSettings.ambientEquatorColor);
            sh.AddDirectionalLight(Vector3.up, RenderSettings.ambientSkyColor - RenderSettings.ambientEquatorColor, 1f);
            sh.AddDirectionalLight(Vector3.down, RenderSettings.ambientGroundColor - RenderSettings.ambientEquatorColor, 1f);
            RenderSettings.ambientProbe = sh;

            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = look.Horizon;
            RenderSettings.fogStartDistance = FogRange.x;
            RenderSettings.fogEndDistance = FogRange.y;

            if (SkyMaterial != null)
            {
                SkyMaterial.SetColor(TopColor, look.SkyTop);
                SkyMaterial.SetColor(HorizonColor, look.Horizon);
                SkyMaterial.SetColor(SunColor, look.Sun * look.SkySunIntensity);
                SkyMaterial.SetColor(CloudColor, look.Cloud);
                SkyMaterial.SetVector(SunDirection, look.SkySunDirection.normalized);
                RenderSettings.skybox = SkyMaterial;
            }

            Shader.SetGlobalFloat(ExposureId, look.Exposure);   // FinalGrade pass

            if (WaterMaterial != null)
            {
                WaterMaterial.SetColor("_Deep", look.WaterDeep);
                WaterMaterial.SetColor("_Shallow", look.WaterShallow);
                WaterMaterial.SetColor("_SkyTop", look.SkyTop);
                WaterMaterial.SetColor("_Horizon", look.Horizon);
                WaterMaterial.SetColor("_SunColor", look.Sun * look.SkySunIntensity);
                WaterMaterial.SetVector("_SunDir", look.SkySunDirection.normalized);
                WaterMaterial.SetVector("_KeyDir", -look.SunDirection.normalized);   // towards the key light
                WaterMaterial.SetVector("_FogRange", FogRange);
            }

            if (Sun != null)
                RenderSettings.sun = Sun;
        }
    }
}
