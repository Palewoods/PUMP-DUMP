// The sky: the fog's colour at the horizon, streaks of cloud, and stars at night.
Shader "PumpDump/Sky"
{
    Properties
    {
        _Horizon("Horizon (the fog's colour)", Color) = (0.3, 0.17, 0.12, 1)
        _Top("Overhead", Color) = (0.05, 0.05, 0.1, 1)
        [HDR] _Cloud("Lit cloud", Color) = (0.8, 0.35, 0.2, 1)
        _Stars("Stars", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" }
        Cull Off
        ZWrite Off

        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Horizon, _Top, _Cloud;
                half _Stars;
            CBUFFER_END

            struct Varyings { float4 positionCS : SV_POSITION; float3 way : TEXCOORD0; };

            Varyings Vert(float4 positionOS : POSITION)
            {
                Varyings o;
                o.positionCS = TransformObjectToHClip(positionOS.xyz);
                o.way = positionOS.xyz;
                return o;
            }

            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }

            float Noise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f * f * (3 - 2 * f);
                return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y);
            }

            half4 Frag(Varyings i) : SV_Target
            {
                float3 way = normalize(i.way);
                float up = max(way.y, 0);
                half3 colour = lerp(_Horizon.rgb, _Top.rgb, smoothstep(0.02, 0.6, up));
                // A flat layer of cloud overhead, stretched thin by the wind.
                float2 at = way.xz / (up + 0.12) * float2(1.6, 3.4) + _Time.y * 0.006;
                float cloud = Noise(at) * 0.55 + Noise(at * 2.3 + 5) * 0.3 + Noise(at * 5.1 + 9) * 0.15;
                float lump = smoothstep(0.48, 0.78, cloud);
                half3 shade = lerp(_Cloud.rgb, _Top.rgb * 0.7, smoothstep(0.55, 0.9, cloud));
                float hide = smoothstep(0.03, 0.2, up);
                colour = lerp(colour, shade, lump * hide * 0.75);
                float2 cell = floor(way.xz / (up + 0.3) * 90);
                colour += _Stars * step(0.988, Hash(cell)) * Hash(cell + 3) * hide * (1 - lump) * 0.9;
                return half4(colour, 1);
            }
            ENDHLSL
        }
    }
}
