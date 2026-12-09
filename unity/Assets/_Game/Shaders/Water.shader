// BOUNCE STORM water: a 1:1 port of the browser version's water shader (index.html).
//   - 4 travelling sine waves move the vertices (the same set WaterSurface.WaveHeight uses
//     for floating props), plus 6 small ripple waves that only bend the normal.
//   - Fresnel blend between a deep/shallow body colour and the reflected sky gradient.
//   - Sun glint and key-light glint, wave-crest whitecaps, shallow tint and a wobbling
//     foam ring around up to 3 islands, slow cloud shadows, and fog to the horizon colour.
// The browser's maths runs in its own coordinates (x right, z towards the camera), so the
// shader converts Unity world positions with Browser = (x + 24, y, 36 - z) and flips the
// normal's z back. Time (_WaterT, in browser frames) and scroll (_WaterScroll) are globals
// set by WaterSurface; colours and light directions come from the stage look.
Shader "BounceStorm/Water"
{
    Properties
    {
        _Deep ("Deep", Color) = (0.039, 0.345, 0.627, 1)
        _Shallow ("Shallow", Color) = (0.212, 0.839, 0.784, 1)
        _SkyTop ("Sky Top", Color) = (0.11, 0.39, 0.82, 1)
        _Horizon ("Horizon", Color) = (0.66, 0.86, 1, 1)
        _SunColor ("Sun (colour x sky intensity)", Color) = (1.1, 1.04, 0.92, 1)
        _SunDir ("Towards Sun", Vector) = (-0.2, 0.24, 1, 0)
        _KeyDir ("Towards Key Light", Vector) = (-0.35, 1.2, 0.7, 0)
        _FogRange ("Fog Start / End", Vector) = (150, 330, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Water"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Deep, _Shallow, _SkyTop, _Horizon, _SunColor;
                float4 _SunDir, _KeyDir, _FogRange;
            CBUFFER_END

            // Globals from WaterSurface.
            float _WaterT;            // browser frames (bgY)
            float _WaterScroll;       // bgY * 0.11
            float4 _WaterIslands[3];  // Unity centre x, z, radius x, radius z (radius 0 = none)

            static const float BrowserOffsetX = 24.0;
            static const float BrowserOffsetZ = 36.0;

            float2 ToBrowserXZ(float3 w) { return float2(w.x + BrowserOffsetX, BrowserOffsetZ - w.z); }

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
                // GLSL mat2(1.6,1.2,-1.2,1.6) is column-major: (1.6x - 1.2y, 1.2x + 1.6y).
                for (int i = 0; i < 5; i++)
                {
                    if (i >= n) break;
                    s += a * vn(p);
                    p = float2(1.6 * p.x - 1.2 * p.y, 1.2 * p.x + 1.6 * p.y) + float2(17.3, 9.1);
                    a *= 0.5;
                }
                return s + a * 0.5;
            }

            // The browser's sky with no disc and no clouds (what the water reflects).
            float3 Sky(float3 d)
            {
                float y = max(d.y, 0.0), s = max(dot(d, normalize(_SunDir.xyz)), 0.0);
                return lerp(_Horizon.rgb, _SkyTop.rgb, pow(y, 0.45)) + _SunColor.rgb * (pow(s, 8.0) * 0.18 + pow(s, 180.0) * 1.5);
            }

            // x = height, yz = slope (browser x, z). [dirX, dirZ, k, amp, speed]
            float3 Wave(float2 p, float2 d, float k, float amp, float speed)
            {
                float ph = dot(d, p) * k - _WaterT * speed;
                return float3(sin(ph), cos(ph) * k * d) * amp;
            }
            float3 Wav(float2 p)
            {
                return Wave(p, float2(0, 1), 0.16, 0.32, 0.035)
                     + Wave(p, float2(0.8, 0.6), 0.21, 0.18, 0.05)
                     + Wave(p, float2(-0.7, 0.71), 0.12, 0.25, 0.022)
                     + Wave(p, float2(0.3, -0.95), 0.37, 0.08, 0.07);
            }

            struct Attributes { float4 positionOS : POSITION; };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float2 p : TEXCOORD1;   // browser water coords (scrolling)
            };

            Varyings Vert(Attributes input)
            {
                Varyings o;
                float3 w = TransformObjectToWorld(input.positionOS.xyz);
                float2 b = ToBrowserXZ(w);
                o.p = float2(b.x, b.y - _WaterScroll);
                w.y += Wav(o.p).x;
                o.positionWS = w;
                o.positionCS = TransformWorldToHClip(w);
                return o;
            }

            float2 Ripple(float2 p, float2 d, float f, float sp, float amp, float t)
            {
                return d * cos(dot(d, p) * f + t * sp) * amp;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                float2 P = i.p;
                float3 w = Wav(P);
                float t = _WaterT * 0.05;
                float2 rp = Ripple(P, float2(0.9553, 0.2955), 1.90, 1.10, 0.0238, t)
                          + Ripple(P, float2(0.1700, 0.9854), 2.70, -1.30, 0.0193, t)
                          + Ripple(P, float2(-0.6663, 0.7457), 3.60, 1.70, 0.0162, t)
                          + Ripple(P, float2(-0.7259, -0.6878), 5.10, -2.00, 0.0132, t)
                          + Ripple(P, float2(0.3780, -0.9258), 7.30, 2.40, 0.0106, t)
                          + Ripple(P, float2(0.6216, 0.7833), 9.70, -2.90, 0.0090, t);

                float3 camPos = GetCameraPositionWS();
                float dist = length(camPos - i.positionWS);
                rp /= 1.0 + dist * 0.012;
                float3 nb = normalize(float3(-w.y - rp.x, 1.0, -w.z - rp.y));
                float3 n = float3(nb.x, nb.y, -nb.z);                       // back to Unity space
                float3 v = normalize(camPos - i.positionWS);

                float fr = 0.02 + 0.98 * pow(1.0 - max(dot(n, v), 0.0), 5.0);
                float3 r = reflect(-v, n);
                r.y = abs(r.y) + 0.02;
                float3 sk = Sky(normalize(r));

                // Islands: shallow tint inside, foam ring at the shore.
                float sh = 0.0, fo = 0.0;
                for (int k = 0; k < 3; k++)
                {
                    float4 isl = _WaterIslands[k];
                    if (isl.z <= 0.0) continue;
                    float2 e = float2(i.positionWS.x - isl.x, -(i.positionWS.z - isl.y)) / isl.zw;
                    float d = length(e), an = atan2(e.y, e.x);
                    sh = max(sh, 1.0 - smoothstep(1.0, 1.9, d));
                    float rr = 1.07 + 0.04 * sin(an * 6.0 + _WaterT * 0.03) + 0.035 * sin(_WaterT * 0.05 + an * 3.0);
                    fo = max(fo, (1.0 - smoothstep(0.0, 0.06, abs(d - rr))) * (0.5 + 0.5 * vn(e * 9.0 + _WaterT * 0.02))
                               + (1.0 - smoothstep(0.96, 1.05, d)));
                }

                float cr = smoothstep(0.3, 0.9, w.x + (fbm(P * 0.45 + _WaterT * 0.004, 3) - 0.5) * 0.7);
                float3 b = lerp(_Deep.rgb, _Shallow.rgb, sh * 0.9);
                b = lerp(b * 0.75, b * 1.3 + _Shallow.rgb * 0.12, smoothstep(-0.6, 0.6, w.x));

                float3 c = lerp(b, sk, fr);
                float sg = max(dot(reflect(-normalize(_SunDir.xyz), n), v), 0.0);
                float kg = max(dot(reflect(-normalize(_KeyDir.xyz), n), v), 0.0);
                c += _SunColor.rgb * (pow(sg, 500.0) * 5.0 + pow(sg, 30.0) * 0.12 + pow(kg, 60.0) * 0.25);
                c = lerp(c, float3(0.92, 0.97, 1.0), saturate(cr * 0.3 + fo * 0.85));
                c *= 1.0 - 0.35 * smoothstep(0.45, 0.75, fbm(P * 0.018 + float2(_WaterT * 0.0006, 0.0), 4));
                c = lerp(c, _Horizon.rgb, smoothstep(_FogRange.x, _FogRange.y, dist));
                return half4(c, 1.0);
            }
            ENDHLSL
        }
    }
}
