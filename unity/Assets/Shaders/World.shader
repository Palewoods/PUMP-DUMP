// The level's surfaces: URP's own lighting, with shade painted into the vertices and puddles on level ground.
Shader "PumpDump/World"
{
    Properties
    {
        [MainTexture] _BaseMap("Texture", 2D) = "white" {}
        [NoScaleOffset] [Normal] _BumpMap("Bumps", 2D) = "bump" {}
        [MainColor] _BaseColor("Tint", Color) = (1, 1, 1, 1)
        _Smoothness("Smoothness", Range(0, 1)) = 0.25
        _Metallic("Metallic", Range(0, 1)) = 0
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
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BOX_PROJECTION
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_ATLAS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            // Or the light on what you're holding falls on the ground as well.
            #pragma multi_compile _ _LIGHT_LAYERS
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Twist.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);
            TEXTURE2D(_BumpMap);
            SAMPLER(sampler_BumpMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _BaseColor;
                half _Smoothness, _Metallic, _Wet, _Cull, _Cutoff;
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
                half4 texel = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                // Which way the picture runs across the surface, worked out here: the meshes don't carry it.
                float3 px = ddx(i.positionWS), py = ddy(i.positionWS);
                float2 ux = ddx(i.uv), uy = ddy(i.uv);
                float3 across = cross(py, normal) * ux.x + cross(normal, px) * uy.x, along = cross(py, normal) * ux.y + cross(normal, px) * uy.y;
                float most = rsqrt(max(max(dot(across, across), dot(along, along)), 1e-20));
                half3 bump = UnpackNormal(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, i.uv));
                half3 flat = normal;
                normal = normalize(across * most * bump.x + along * most * bump.y + normal * bump.z);
                // Broad stains, so a big wall isn't one flat repeat.
                float2 on = flat.y > 0.7 ? i.positionWS.xz : float2(i.positionWS.x + i.positionWS.z, i.positionWS.y * 0.6);
                half stain = 0.8 + 0.4 * (Noise(on / 330) * 0.65 + Noise(on / 90 + 7) * 0.35);
                // Water settles in the low patches; what's lower in the picture floods first.
                half luma = dot(texel.rgb, half3(0.4, 0.4, 0.2));
                float pool = Noise(i.positionWS.xz / 260) * 0.7 + Noise(i.positionWS.xz / 70 + 3) * 0.3;
                half wet = _Wet * smoothstep(0.52, 0.6, pool - luma * 0.12) * step(0.9, flat.y);
                normal = normalize(lerp(normal, flat, wet));

                SurfaceData surface = (SurfaceData)0;
                surface.albedo = texel.rgb * _BaseColor.rgb * i.colour.rgb * stain * lerp(1, 0.42, wet);
                surface.metallic = _Metallic;
                surface.smoothness = lerp(_Smoothness * (0.6 + luma), 0.93, wet);
                surface.occlusion = lerp(0.5, 1, i.colour.g);
                surface.alpha = 1;

                InputData input = (InputData)0;
                input.positionWS = i.positionWS;
                input.positionCS = i.positionCS;
                input.normalWS = normal;
                input.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.positionWS);
                input.shadowCoord = TransformWorldToShadowCoord(i.positionWS);
                input.fogCoord = i.fog;
                input.bakedGI = SampleSH(normal);
                input.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS);
                input.shadowMask = half4(1, 1, 1, 1);

                half4 colour = UniversalFragmentPBR(input, surface);
                colour.rgb = MixFog(colour.rgb, i.fog);
                return half4(colour.rgb, 1);
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
    }
}
