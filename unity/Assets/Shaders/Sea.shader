// Open water: a few long swells added up, foam on their backs, and a hole where the ship is.
Shader "PumpDump/Sea"
{
    Properties
    {
        _Deep("Water", Color) = (0.018, 0.035, 0.04, 1)
        _Foam("Foam", Color) = (0.5, 0.54, 0.55, 1)
        _Swell("Swell", Range(0, 1)) = 1
        _Way("How fast it goes by", Float) = 0
        // Half its width, where the bow starts to narrow, how long that takes, and the stern. No width: no ship.
        _Ship("Ship", Vector) = (0, 0, 1, 0)
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Deep, _Foam;
                float4 _Ship;
                float _Swell, _Way;
            CBUFFER_END

            struct Varyings { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; float2 at : TEXCOORD1; float fog : TEXCOORD2; float high : TEXCOORD3; };

            /// Height, and how it slopes each way.
            float3 Swell(float2 p)
            {
                const float4 waves[5] = { float4(0.96, 0.28, 1500, 36), float4(0.6, -0.8, 860, 24), float4(-0.5, 0.87, 450, 12), float4(0.89, 0.45, 230, 6), float4(-0.2, -0.98, 120, 2.6) };
                float3 sum = 0;
                for (int i = 0; i < 5; i++)
                {
                    float k = 6.2832 / waves[i].z, angle = dot(p, waves[i].xy) * k + _Time.y * sqrt(386 * k);
                    sum.x += sin(angle) * waves[i].w;
                    sum.yz += cos(angle) * waves[i].w * k * waves[i].xy;
                }
                return sum * _Swell;
            }

            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }

            float Noise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f * f * (3 - 2 * f);
                return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y);
            }

            Varyings Vert(float4 positionOS : POSITION)
            {
                Varyings o;
                o.positionWS = TransformObjectToWorld(positionOS.xyz);
                o.at = o.positionWS.xz - float2(0, _Way * _Time.y);
                o.high = Swell(o.at).x;
                o.positionWS.y += o.high;
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.fog = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                float beside = 1e5;
                if (_Ship.x > 0)
                {
                    float3 p = i.positionWS;
                    float narrow = saturate((_Ship.y - p.z) / _Ship.z);
                    beside = max(max(abs(p.x) - _Ship.x * sqrt(1 - narrow * narrow), p.z - _Ship.w), _Ship.y - _Ship.z - p.z);
                    clip(beside + 6);
                }
                float2 slope = Swell(i.at).yz;
                float2 fine = i.at / 26 + _Time.y * 0.7;
                slope += (float2(Noise(fine), Noise(fine + 31)) - 0.5) * 0.35 + (float2(Noise(fine * 0.31 + 7), Noise(fine * 0.31 + 19)) - 0.5) * 0.3;
                half3 normal = normalize(float3(-slope.x, 1, -slope.y));
                half3 view = GetWorldSpaceNormalizeViewDir(i.positionWS);
                Light sun = GetMainLight();
                half3 lit = SampleSH(normal) + sun.color * saturate(dot(normal, sun.direction)) * 0.6;
                half facing = pow(1 - saturate(dot(normal, view)), 4);
                half3 colour = _Deep.rgb * lit * 1.6 + lerp(unity_FogColor.rgb, SampleSH(half3(0, 1, 0)), 0.5) * lerp(0.05, 0.7, facing);
                colour += sun.color * pow(saturate(dot(normal, normalize(sun.direction + view))), 90) * 0.8;
                // Torn along the crests, and white where it breaks on her side.
                float torn = Noise(i.at / float2(34, 90)) * 0.6 + Noise(i.at / float2(11, 26) + 5) * 0.4;
                float foam = smoothstep(0.5, 0.8, torn * 0.62 + i.high / 105 * step(0.01, _Swell));
                foam = max(foam, smoothstep(0.32, 0.6, torn + 0.35 * exp(-beside / 60)) * exp(-beside / 130));
                colour = lerp(colour, _Foam.rgb * lit, foam * 0.85);
                return half4(MixFog(colour, i.fog), 1);
            }
            ENDHLSL
        }
    }
}
