// The level's surfaces: plain, with shade painted into the vertices and puddles on level ground.
Shader "PumpDump/World"
{
    Properties
    {
        [MainTexture] _BaseMap("Texture", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1, 1, 1, 1)
        _Wet("Puddles", Range(0, 1)) = 0
        [HideInInspector] _Cull("Cull", Float) = 2
        [HideInInspector] _Cutoff("Cutoff", Float) = 0.5
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            // Behind any model that's flush with it, or they flicker.
            Offset 1, 1

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            // Or the light on what you're holding falls on the ground as well.
            #pragma multi_compile _ _LIGHT_LAYERS
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "Plain.hlsl"
            #include "Twist.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);
            float4 _BaseMap_TexelSize;
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _BaseColor;
                half _Wet, _Cull, _Cutoff;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                half4 colour : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half3 normalWS : TEXCOORD2;
                half4 colour : TEXCOORD3;
                float fog : TEXCOORD4;
            };

            Varyings Vert(Attributes v)
            {
                Varyings o;
                float3 normal = TransformObjectToWorldNormal(v.normalOS);
                o.positionWS = Twist(TransformObjectToWorld(v.positionOS.xyz), normal);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = normal;
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.colour = v.colour;
                o.fog = ComputeFogFactor(o.positionCS.z);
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
                half3 normal = normalize(i.normalWS);
                half3 texel = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb;
                float3 at = Snapped(i.positionWS, i.uv, _BaseMap_TexelSize.zw);
                // Broad stains, so a big wall isn't one flat repeat.
                float2 on = normal.y > 0.7 ? at.xz : float2(at.x + at.z, at.y * 0.6);
                half stain = 0.74 + 0.52 * (Noise(on / 330) * 0.6 + Noise(on / 90 + 7) * 0.4);
                // Water settles in the low patches: darker, and with a bit of the sky in it.
                half luma = dot(texel, half3(0.4, 0.4, 0.2));
                half wet = _Wet * step(0.55, Noise(at.xz / 260) * 0.7 + Noise(at.xz / 70 + 3) * 0.3 - luma * 0.12) * step(0.9, normal.y);
                half3 way = normalize(at - _WorldSpaceCameraPos);
                half3 sky = SampleSH(half3(way.x, 0.3, way.z)) * wet * 0.35 * pow(1 - saturate(-way.y), 3);
                return Plain(texel * _BaseColor.rgb * i.colour.rgb * stain * lerp(1, 0.5, wet), normal, at, i.positionCS, lerp(0.5, 1, i.colour.g), sky, i.fog);
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
    }
}
