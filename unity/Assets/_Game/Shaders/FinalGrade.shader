// BOUNCE STORM final grade: a 1:1 port of the browser version's FIN pass (index.html).
//   exposure per stage look -> fitted ACES curve -> saturation x1.12 -> gamma 2.2
//   -> 20% S-curve -> vignette (1 - |uv - 0.5|^2 * 0.6).
// Runs as a Full Screen Pass after URP's post-processing (which only adds bloom; URP
// tonemapping stays off so this is the one tonemapper). The browser writes the gamma
// value straight to the canvas; here it goes back to linear so URP's final sRGB
// encode reproduces the same value.
Shader "Hidden/BounceStorm/FinalGrade"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend Off

        Pass
        {
            Name "FinalGrade"

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            float _BS_Exposure;   // stage look exposure (browser uEx), set by StageLookApplier

            float3 Aces(float3 x) { return saturate((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)); }

            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 uv = input.texcoord;
                float3 c = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv).rgb;
                float exposure = _BS_Exposure > 0 ? _BS_Exposure : 0.75;
                c = Aces(c * exposure);
                float l = dot(c, float3(0.2126, 0.7152, 0.0722));
                c = max(lerp(l.xxx, c, 1.12), 0.0);
                c = pow(c, 1.0 / 2.2);
                c = lerp(c, c * c * (3.0 - 2.0 * c), 0.2);
                float2 q = uv - 0.5;
                c *= 1.0 - dot(q, q) * 0.6;
                return half4(SRGBToLinear(saturate(c)), 1.0);
            }
            ENDHLSL
        }
    }
}
