// BOUNCE STORM sky: palette gradient from horizon to zenith with a soft sun glow.
// Matches the browser version's sky (top colour, horizon colour, sun).
Shader "BounceStorm/GradientSky"
{
    Properties
    {
        _TopColor ("Top Color", Color) = (0.11, 0.39, 0.82, 1)
        _HorizonColor ("Horizon Color", Color) = (0.66, 0.86, 1, 1)
        _BottomColor ("Below Horizon Color", Color) = (0.66, 0.86, 1, 1)
        _Exponent ("Gradient Exponent", Range(0.1, 4)) = 0.6
        _SunColor ("Sun Color", Color) = (1, 0.95, 0.84, 1)
        _SunDirection ("Sun Direction (towards sun)", Vector) = (-0.2, 0.24, 1, 0)
        _SunSize ("Sun Size", Range(0.9, 0.9999)) = 0.9985
        _SunGlow ("Sun Glow", Range(0, 2)) = 0.6
    }

    SubShader
    {
        Tags { "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" "RenderPipeline" = "UniversalPipeline" }
        Cull Off
        ZWrite Off

        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _TopColor;
                float4 _HorizonColor;
                float4 _BottomColor;
                float _Exponent;
                float4 _SunColor;
                float4 _SunDirection;
                float _SunSize;
                float _SunGlow;
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; };
            struct Varyings { float4 positionCS : SV_POSITION; float3 dir : TEXCOORD0; };

            Varyings Vert(Attributes input)
            {
                Varyings o;
                o.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                o.dir = input.positionOS.xyz;
                return o;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                float3 d = normalize(i.dir);
                float up = saturate(d.y);
                float3 col = lerp(_HorizonColor.rgb, _TopColor.rgb, pow(up, _Exponent));
                col = d.y < 0 ? lerp(_HorizonColor.rgb, _BottomColor.rgb, saturate(-d.y * 4)) : col;

                float s = dot(d, normalize(_SunDirection.xyz));
                float disc = smoothstep(_SunSize, _SunSize + 0.0005, s);
                float glow = pow(saturate(s), 64) * _SunGlow;
                col += _SunColor.rgb * (disc + glow);
                return half4(col, 1);
            }
            ENDHLSL
        }
    }
}
