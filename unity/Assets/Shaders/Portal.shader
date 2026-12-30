// What's on the other side of a doorway that leads somewhere else: a picture of it, taken from where you'd be standing there.
Shader "PumpDump/Portal"
{
    Properties
    {
        [MainTexture] _BaseMap("View", 2D) = "black" {}
        [MainColor] _BaseColor("Instead of a view", Color) = (0, 0, 0, 1)
        _Blank("No view", Float) = 1
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "IgnoreProjector" = "True" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Cull Back

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_BaseMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _BaseColor;
                float _Blank;
            CBUFFER_END

            float4 Vert(float4 at : POSITION) : SV_POSITION { return TransformObjectToHClip(at.xyz); }

            half4 Frag(float4 at : SV_POSITION) : SV_Target
            {
                if (_Blank > 0.5) return _BaseColor;
                return half4(SAMPLE_TEXTURE2D_LOD(_BaseMap, sampler_PointClamp, at.xy / _ScaledScreenParams.xy, 0).rgb, 1);
            }
            ENDHLSL
        }
    }
}
