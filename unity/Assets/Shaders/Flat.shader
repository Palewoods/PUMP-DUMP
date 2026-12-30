// Unlit pictures: fire, smoke, glows, lit windows, painted shade.
Shader "PumpDump/Flat"
{
    Properties
    {
        [MainTexture] _BaseMap("Texture", 2D) = "white" {}
        [MainColor][HDR] _BaseColor("Colour", Color) = (1, 1, 1, 1)
        _Cutoff("Cut below", Range(0, 1)) = 0.01
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend("Source blend", Float) = 5
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend("Destination blend", Float) = 10
        [Toggle] _ZWrite("Write depth", Float) = 0
        _Fade("0: fogged, 1: fog fades it out (for added light), 2: no fog", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "IgnoreProjector" = "True" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend [_SrcBlend] [_DstBlend]
            ZWrite [_ZWrite]
            Cull Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Twist.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _BaseColor;
                half _Cutoff, _SrcBlend, _DstBlend, _ZWrite, _Fade;
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; half4 colour : COLOR; };
            struct Varyings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; half4 colour : TEXCOORD1; float fog : TEXCOORD2; };

            Varyings Vert(Attributes v)
            {
                Varyings o;
                float3 none = 0;
                o.positionCS = TransformWorldToHClip(Twist(TransformObjectToWorld(v.positionOS.xyz), none));
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.colour = v.colour;
                o.fog = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                half4 c = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv) * i.colour * _BaseColor;
                c.a = saturate(c.a); // colours over 1 are for brightness; more than solid would turn what's behind inside out
                clip(c.a - _Cutoff);
                if (_Fade < 1.5) c.rgb = _Fade > 0.5 ? c.rgb * ComputeFogIntensity(i.fog) : MixFog(c.rgb, i.fog);
                return c;
            }
            ENDHLSL
        }
    }
}
