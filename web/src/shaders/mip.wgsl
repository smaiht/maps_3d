@group(0) @binding(0) var t: texture_2d<f32>;
@group(0) @binding(1) var s: sampler;
struct O { @builtin(position) pos: vec4f, @location(0) uv: vec2f }
@vertex fn vs(@builtin(vertex_index) i: u32) -> O { let q = vec2f(f32((i << 1u) & 2u), f32(i & 2u)); var o: O; o.pos = vec4f(q*vec2f(2., -2.)+vec2f(-1., 1.), 0., 1.); o.uv = q; return o; }
@fragment fn fs(v: O) -> @location(0) vec4f { return textureSample(t, s, v.uv); }
