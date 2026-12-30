// Corridors that wring themselves out as you walk down them. Nothing really moves: it's always straight where you're standing.
#ifndef PUMPDUMP_TWIST
#define PUMPDUMP_TWIST

// Where up to eight of them start and end along z, how much they turn to a unit, and how far off x = 0 they still count.
float4 _Twists[8];
float _TwistCount;

float3 Twist(float3 at, inout float3 normal)
{
    for (int i = 0; i < (int)_TwistCount; i++)
    {
        float4 t = _Twists[i];
        if (at.z <= t.x || at.z >= t.y || abs(at.x) > t.w) continue;
        float here = clamp(_WorldSpaceCameraPos.z, t.x, t.y);
        float a = t.z * (at.z - here) * smoothstep(0, 260, at.z - t.x) * smoothstep(0, 260, t.y - at.z);
        float s, c;
        sincos(a, s, c);
        float2x2 turn = float2x2(c, -s, s, c);
        at.xy = mul(turn, at.xy - float2(0, 70)) + float2(0, 70);
        normal.xy = mul(turn, normal.xy);
    }
    return at;
}
#endif
