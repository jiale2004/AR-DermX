#include <metal_stdlib>
using namespace metal;

struct FluidUniforms {
    float time;
    float speed;
    float2 resolution;
    float3 deepBlue;
    float padDeepBlue;
    float3 mint;
    float padMint;
};

struct FluidVertexOut {
    float4 position [[position]];
    float2 uv;
};

vertex FluidVertexOut fluidVertex(uint vertexID [[vertex_id]]) {
    const float2 positions[6] = {
        {-1.0, -1.0}, {1.0, -1.0}, {-1.0, 1.0},
        {-1.0, 1.0},  {1.0, -1.0}, {1.0, 1.0}
    };
    FluidVertexOut out;
    out.position = float4(positions[vertexID], 0.0, 1.0);
    out.uv = positions[vertexID] * 0.5 + 0.5;
    return out;
}

static float3 permute(float3 x) {
    return fmod((x * 34.0 + 1.0) * x, 289.0);
}

static float snoise(float2 v) {
    const float4 C = float4(
        0.211324865405187, 0.366025403784439,
        -0.577350269189626, 0.024390243902439
    );
    float2 i = floor(v + dot(v, C.yy));
    float2 x0 = v - i + dot(i, C.xx);
    float2 i1 = (x0.x > x0.y) ? float2(1.0, 0.0) : float2(0.0, 1.0);
    float4 x12 = x0.xyxy + C.xxzz;
    x12.xy -= i1;
    i = fmod(i, 289.0);
    float3 p = permute(permute(i.y + float3(0.0, i1.y, 1.0)) + i.x + float3(0.0, i1.x, 1.0));
    float3 m = max(
        0.5 - float3(dot(x0, x0), dot(x12.xy, x12.xy), dot(x12.zw, x12.zw)),
        0.0
    );
    m = m * m;
    m = m * m;
    float3 x = 2.0 * fract(p * C.www) - 1.0;
    float3 h = abs(x) - 0.5;
    float3 ox = floor(x + 0.5);
    float3 a0 = x - ox;
    m *= 1.79284291400159 - 0.85373472095314 * (a0 * a0 + h * h);
    float3 g;
    g.x = a0.x * x0.x + h.x * x0.y;
    g.yz = a0.yz * x12.xz + h.yz * x12.yw;
    return 130.0 * dot(m, g);
}

static float fbm(float2 p) {
    float value = 0.0;
    float amplitude = 0.5;
    float2x2 rot = float2x2(0.8, 0.6, -0.6, 0.8);
    for (int i = 0; i < 5; i++) {
        value += amplitude * snoise(p);
        p = rot * p * 2.02 + float2(17.3, 9.1);
        amplitude *= 0.5;
    }
    return value;
}

fragment float4 fluidFragment(
    FluidVertexOut in [[stage_in]],
    constant FluidUniforms &u [[buffer(0)]]
) {
    float2 uv = in.position.xy / u.resolution;
    float aspect = u.resolution.x / u.resolution.y;
    float2 centered = (uv - 0.5) * float2(aspect, 1.0);

    float swirl = u.time * u.speed * 0.18;
    float c = cos(swirl);
    float s = sin(swirl);
    float2 spun = float2(c * centered.x - s * centered.y, s * centered.x + c * centered.y);
    float radius = length(spun);

    float2 flow = spun;
    flow += float2(
        fbm(spun * 1.35 + float2(u.time * u.speed * 0.07, 0.0)),
        fbm(spun * 1.35 + float2(4.2, u.time * u.speed * 0.09))
    ) * 0.42;

    float dunes = fbm(flow * 1.55 + float2(u.time * u.speed * 0.05, -u.time * u.speed * 0.04));
    dunes = dunes * 0.5 + 0.5;

    float chroma = smoothstep(0.22, 0.78, dunes);
    chroma += 0.08 * sin(radius * 6.0 - u.time * u.speed * 0.35);
    chroma = clamp(chroma, 0.0, 1.0);

    float3 color = mix(u.deepBlue, u.mint, chroma);
    color *= 1.0 - 0.12 * radius;
    color = pow(color, float3(0.96));
    return float4(color, 1.0);
}
