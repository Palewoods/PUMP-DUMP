// How everything solid is lit: dull, from the sun and the lamps, in the pixels of its own picture. No shine and no bumps;
// those are painted on.
#ifndef PUMPDUMP_PLAIN
#define PUMPDUMP_PLAIN

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

// The middle of the picture's pixel that this bit of a surface shows, so a whole one is lit alike.
float3 Snapped(float3 at, float2 uv, float2 size)
{
    float2 spot = uv * size, off = floor(spot) + 0.5 - spot;
    float2 sx = ddx(spot), sy = ddy(spot);
    float d = sx.x * sy.y - sx.y * sy.x;
    // Far off, where a pixel of the screen covers more than one of the picture's, there's nothing to snap to.
    if (abs(d) < 1e-7 || max(dot(sx, sx), dot(sy, sy)) > 1) return at;
    float2 k = float2(off.x * sy.y - off.y * sy.x, off.y * sx.x - off.x * sx.y) / d;
    return at + ddx(at) * k.x + ddy(at) * k.y;
}

// Only so many shades, and below the first there's nothing: since no two pixels of a picture are quite as bright,
// it goes dark in specks.
half3 Stepped(half3 c)
{
    half most = max(max(c.r, c.g), max(c.b, 1e-5));
    half shade = floor(sqrt(most) * 26 - 0.35) / 25;
    return shade <= 0 ? 0 : c * (shade * shade / most);
}

// Right beside a lamp everything goes the lamp's own colour, and the painting's lost: past a point, more light does less.
half3 Spared(half3 c, half3 albedo)
{
    half most = max(max(c.r, c.g), max(c.b, 1e-5)), light = most / max(max(albedo.r, albedo.g), max(albedo.b, 0.02)), over = light - 1.5;
    return over <= 0 ? c : c * ((1.5 + over / (1 + over / 1.5)) / light);
}

half4 Plain(half3 albedo, half3 normal, float3 at, float4 positionCS, half shade, half3 glow, float fog)
{
    SurfaceData surface = (SurfaceData)0;
    surface.albedo = albedo;
    surface.occlusion = 1;
    surface.alpha = 1;
    InputData input = (InputData)0;
    input.positionWS = at;
    input.positionCS = positionCS;
    input.normalWS = normal;
    input.viewDirectionWS = GetWorldSpaceNormalizeViewDir(at);
    input.shadowCoord = TransformWorldToShadowCoord(at);
    input.bakedGI = SampleSH(normal) * shade;
    input.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(positionCS);
    input.shadowMask = half4(1, 1, 1, 1);
    half3 c = Stepped(Spared(UniversalFragmentBlinnPhong(input, surface).rgb, albedo)) + glow;
    return half4(MixFog(c, fog), 1);
}
#endif
