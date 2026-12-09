// BOUNCE STORM sky: a 1:1 port of the browser version's sky() (index.html).
//   Gradient from horizon to zenith, a soft sun glow and a bright sun disc,
//   fbm clouds projected onto a flat layer that drift with the game clock,
//   and a darkening band below the horizon.
// Browser coordinates have z flipped, so cloud lookups use (d.x, -d.z) to keep the
// same pattern. _WaterT (browser frames) is the shared clock set by WaterSurface.
Shader "BounceStorm/GradientSky"
{
    Properties
    {
        _TopColor ("Top Color", Color) = (0.11, 0.39, 0.82, 1)
        _HorizonColor ("Horizon Color", Color) = (0.66, 0.86, 1, 1)
        _SunColor ("Sun (colour x sky intensity)", Color) = (1.1, 1.04, 0.92, 1)
        _SunDirection ("Sun Direction (towards sun)", Vector) = (-0.2, 0.24, 1, 0)
        _CloudColor ("Cloud Color", Color) = (1, 1, 1, 1)
        _Disc ("Sun Disc Strength", Float) = 1
        _CloudOctaves ("Cloud Octaves (0 = no clouds)", Range(0, 5)) = 5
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
                float4 _SunColor;
                float4 _SunDirection;
                float4 _CloudColor;
                float _Disc;
                float _CloudOctaves;
            CBUFFER_END

            float _WaterT;   // shared game clock in browser frames

            float h2(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float vn(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(h2(i), h2(i + float2(1, 0)), f.x), lerp(h2(i + float2(0, 1)), h2(i + 1.0), f.x), f.y);
            }
            float fbm(float2 p, int n)
            {
                float s = 0.0, a = 0.5;
                for (int i = 0; i < 5; i++)
                {
                    if (i >= n) break;
                    s += a * vn(p);
                    p = float2(1.6 * p.x - 1.2 * p.y, 1.2 * p.x + 1.6 * p.y) + float2(17.3, 9.1);
                    a *= 0.5;
                }
                return s + a * 0.5;
            }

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
                if (d.y < 0.0)
                    return half4(lerp(_HorizonColor.rgb, _HorizonColor.rgb * 0.4, smoothstep(0.0, 0.15, -d.y)), 1);

                float y = d.y;
                float s = max(dot(d, normalize(_SunDirection.xyz)), 0.0);
                float3 c = lerp(_HorizonColor.rgb, _TopColor.rgb, pow(y, 0.45)) + _SunColor.rgb * (pow(s, 8.0) * 0.18 + pow(s, 180.0) * 1.5);
                c += _SunColor.rgb * _Disc * smoothstep(0.99975, 0.9999, s) * 40.0;

                int n = (int)_CloudOctaves;
                float2 cp = float2(d.x, -d.z) / (d.y + 0.12) * 1.4 + float2(_WaterT * 0.0012, 0.0);
                float f = n < 1 ? 0.0 : smoothstep(0.55, 0.9, fbm(cp, n)) * smoothstep(0.0, 0.18, d.y);
                c = lerp(c, _CloudColor.rgb * (0.75 + 0.5 * y) + _SunColor.rgb * pow(s, 12.0) * 0.8, f * 0.85);
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
}
