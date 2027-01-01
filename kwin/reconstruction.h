// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

// Separable Catmull-Rom interpolation. Collapse the positive middle
// pair into a hardware bilinear lookup for each outer row and column.
// Keep the four inner samples explicit for a local anti-ringing bound.
static constexpr char reconstruction[] = R"GLSL(#version 140
uniform sampler2D sampler;
in vec2 texcoord0;
out vec4 fragColor;
void main()
{
    vec2 size = vec2(textureSize(sampler, 0));
    vec2 st = texcoord0 * size - 0.5;
    vec2 f = fract(st);
    vec2 base = floor(st) + 0.5;
    vec2 a = 1.0 - f;
    vec2 q = 0.5 * f * a;
    vec2 w0 = -q * a;
    vec2 w1 = a + q * (2.0 - 3.0 * f);
    vec2 w2 = f + q * (3.0 * f - 1.0);
    vec2 w3 = -q * f;
    vec2 middle = w1 + w2;
    vec2 m = (base + w2 / middle) / size;
    vec2 lo = (base - 1.0) / size;
    vec2 hi = (base + 2.0) / size;
    vec2 p = base / size;
    vec2 r = (base + 1.0) / size;
    vec4 A = texture(sampler, p);
    vec4 B = texture(sampler, vec2(r.x,p.y));
    vec4 C = texture(sampler, vec2(p.x,r.y));
    vec4 D = texture(sampler, r);
    vec4 top = w0.x * texture(sampler, lo)
             + middle.x * texture(sampler, vec2(m.x,lo.y))
             + w3.x * texture(sampler, vec2(hi.x,lo.y));
    vec4 bottom = w0.x * texture(sampler, vec2(lo.x,hi.y))
                + middle.x * texture(sampler, vec2(m.x,hi.y))
                + w3.x * texture(sampler, hi);
    vec4 sides = w0.x * texture(sampler, vec2(lo.x,m.y))
               + w3.x * texture(sampler, vec2(hi.x,m.y));
    vec4 result = w0.y * top + w3.y * bottom + middle.y * sides
                + w1.y * (w1.x * A + w2.x * B)
                + w2.y * (w1.x * C + w2.x * D);
    // Estimate a four-neighbour high-pass at the source coordinate.
    // Reuse the outer cubic taps. Offset along the other axis already
    // tracks the positive middle pair to within a small fraction of a pixel.
    vec4 x0 = mix(A, C, f.y);
    vec4 x1 = mix(B, D, f.y);
    vec4 y0 = mix(A, B, f.x);
    vec4 y1 = mix(C, D, f.x);
    vec4 mid = 2.0 * mix(x0, x1, f.x);
    vec4 dx = mid
        - mix(texture(sampler, vec2(lo.x,m.y)), x0, f.x)
        - mix(x1, texture(sampler, vec2(hi.x,m.y)), f.x);
    vec4 dy = mid
        - mix(texture(sampler, vec2(m.x,lo.y)), y0, f.y)
        - mix(y1, texture(sampler, vec2(m.x,hi.y)), f.y);
    // The projected center is already minified. Boost the stretched
    // sides more, fading each axis to zero at exact pixel centers.
    float edge = smoothstep(0.08, 0.42, abs(texcoord0.x - 0.5));
    float strength = mix(0.055, 0.115, edge);
    result += strength * 4.0 * (f.x * a.x * dx + f.y * a.y * dy);
    fragColor = clamp(result, min(min(A,B),min(C,D)), max(max(A,B),max(C,D)));
}
)GLSL";
