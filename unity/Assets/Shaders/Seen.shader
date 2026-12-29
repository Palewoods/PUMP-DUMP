// Somebody whose heart you can hear: red through walls, and red round the edges in plain sight.
Shader "PumpDump/Seen"
{
    Properties
    {
        [MainColor][HDR] _BaseColor("Colour", Color) = (1, 0.1, 0.05, 0.6)
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "IgnoreProjector" = "True" }
        ZWrite Off

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor;
        CBUFFER_END

        struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; };
        struct Varyings { float4 positionCS : SV_POSITION; float3 normal : TEXCOORD0; float3 view : TEXCOORD1; };

        // `nearer`: how far towards you it's moved, for the depth test alone.
        Varyings Place(Attributes v, float nearer)
        {
            Varyings o;
            float3 at = TransformObjectToWorld(v.positionOS.xyz);
            o.positionCS = TransformWorldToHClip(at);
            float3 seen = TransformWorldToView(at);
            seen.z = min(seen.z + nearer, -2);
            float4 moved = TransformWViewToHClip(seen);
            o.positionCS.z = moved.z / moved.w * o.positionCS.w;
            o.normal = TransformObjectToWorldNormal(v.normalOS);
            o.view = GetWorldSpaceViewDir(at);
            return o;
        }
        ENDHLSL

        // Behind something: well behind, or their own arms would count.
        Pass
        {
            Tags { "LightMode" = "SRPDefaultUnlit" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZTest Greater
            // Each pixel once, however many arms and legs are on it.
            Stencil { Ref 1 Comp NotEqual Pass Replace }

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            Varyings Vert(Attributes v) { return Place(v, 45); }
            half4 Frag(Varyings i) : SV_Target { return _BaseColor; }
            ENDHLSL
        }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha One
            ZTest LEqual

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            Varyings Vert(Attributes v) { return Place(v, 0.5); }
            half4 Frag(Varyings i) : SV_Target
            {
                half edge = 1 - saturate(dot(normalize(i.normal), normalize(i.view)));
                return half4(_BaseColor.rgb, _BaseColor.a * (0.15 + edge * edge));
            }
            ENDHLSL
        }
    }
}
