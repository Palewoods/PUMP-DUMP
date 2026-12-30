// Something drawn, not lit: flat black with a few thin white lines crawling over it, and an edge that won't keep still. Eight drawings a
// second. What's painted white stays white.
Shader "PumpDump/Boil"
{
    Properties
    {
        [MainTexture] _BaseMap("Texture", 2D) = "white" {}
        [MainColor] _BaseColor("Colour", Color) = (1, 1, 1, 1)
        _Painted("Has anything white painted on it", Float) = 1
        _Lines("Has lines crawling over it", Float) = 1
        _Middle("The middle of it, in its own space", Vector) = (0, 0, 0, 0)
        _Bend("How far its far end is flung, in the world", Vector) = (0, 0, 0, 0)
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        TEXTURE2D(_BaseMap);
        SAMPLER(sampler_BaseMap);
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4 _BaseColor;
            float4 _Bend;
            float4 _Middle;
            float _Painted, _Lines;
        CBUFFER_END

        struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; float2 uv : TEXCOORD0; };
        struct Varyings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float3 world : TEXCOORD1; };

        float Hash(float3 p)
        {
            p = frac(p * 0.3183099 + 0.1) * 17;
            return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
        }

        float Noise(float3 p)
        {
            float3 i = floor(p), f = p - i;
            f = f * f * (3 - 2 * f);
            return lerp(lerp(lerp(Hash(i), Hash(i + float3(1, 0, 0)), f.x), lerp(Hash(i + float3(0, 1, 0)), Hash(i + float3(1, 1, 0)), f.x), f.y),
                        lerp(lerp(Hash(i + float3(0, 0, 1)), Hash(i + float3(1, 0, 1)), f.x), lerp(Hash(i + float3(0, 1, 1)), Hash(i + 1), f.x), f.y), f.z);
        }

        float Drawing() { return floor(_Time.y * 8); }

        Varyings Vert(Attributes v)
        {
            Varyings o;
            // In inches, whatever size the model came in at.
            float3 at = v.positionOS.xyz * length(unity_ObjectToWorld._m00_m10_m20);
            float3 world = TransformObjectToWorld(v.positionOS.xyz);
            float n = Noise(at * 0.9 + Drawing() * float3(3.7, 1.3, 7.1)) - 0.45;
            world += TransformObjectToWorldNormal(v.normalOS) * n * 0.32;
            float far = saturate((length(at) - 6) / 17);
            world += _Bend.xyz * far * far;
            o.world = world;
            o.positionCS = TransformWorldToHClip(world);
            o.uv = v.uv;
            return o;
        }
        ENDHLSL

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag

            half4 Frag(Varyings i) : SV_Target
            {
                half3 painted = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb;
                if (painted.r * _Painted > 0.12) return half4(0.93, 0.93, 0.93, 1);
                // Drawn across the whole shape at once, on a sheet through the middle of it that faces you, so no line breaks from one tuft to
                // the next. In inches.
                float size = length(unity_ObjectToWorld._m00_m10_m20);
                float3 eye = (TransformWorldToObject(GetCameraPositionWS()) - _Middle.xyz) * size;
                float3 ray = (TransformWorldToObject(i.world) - _Middle.xyz) * size - eye;
                float3 p = eye - ray * (dot(eye, eye) / min(dot(ray, eye), -1e-4));
                // Lines round the hills of a noise that climbs slowly from the collar to the ears, changing as it goes. Each thins away to nothing at its ends.
                float t = _Time.y;
                float n = Noise(p * 0.4 + float3(0.12 * t, 0.09 * t, -0.62 * t)) + 0.3 * Noise(p * 1.1 + float3(-0.2 * t, 0.15 * t, -0.9 * t));
                float shown = smoothstep(0.42, 0.62, Noise(p * 0.3 + float3(7 - 0.1 * t, 3, -0.5 * t)));
                float wide = fwidth(n);
                float off = min(abs(n - 0.5), abs(n - 0.78));
                // Too far off to be lines, they'd only be specks. Between them, nothing: the blackest black there is.
                return half4((half3)(step(off, wide * 0.95 * shown) * step(wide, 0.08) * _Lines * 0.9), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            Cull Off
            ColorMask R

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            half Frag(Varyings i) : SV_Target { return i.positionCS.z; }
            ENDHLSL
        }
    }
}
