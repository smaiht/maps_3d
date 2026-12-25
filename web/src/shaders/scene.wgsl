// Небо и дальняя земля: у них нет своих вершин.
struct K { @builtin(position) pos: vec4f, @location(0) d: vec3f }
@vertex fn sky_vs(@builtin(vertex_index) i: u32) -> K { let q = vec2f(f32((i << 1u) & 2u), f32(i & 2u))*2.-1.; var o: K; o.pos = vec4f(q, 0., 1.); let a = f.inv*vec4f(q, 1., 1.); o.d = a.xyz/a.w; return o; }
@fragment fn sky_fs(v: K) -> @location(0) vec4f {
  let d = normalize(v.d); var c = sky(d, true); let m = dot(d, f.sun.xyz); c += f.sun_c.rgb*(sst(m, .99994, .99998)*14.); if d.z < 0. { c = mix(f.hor.rgb*.92, f.gnd_c.rgb, sst(-d.z, 0., .3)*.5); } return show(c);
}

// Плитка 256 м сеткой: рядом шаг 8 м, вдали 32. По краю юбка вниз, чтобы не было щелей с подробной землёй.
struct L { @builtin(position) pos: vec4f, @location(0) rel: vec3f, @location(1) p: vec2f }
override N: u32 = 32u;
fn hgt(p: vec2f) -> f32 { let s = vec2f(textureDimensions(hgt_t)); let q = clamp((p+vec2f(3584., 3072.))/4., vec2f(0.), s-1.001); let i = vec2i(q); let u = fract(q); let a = textureLoad(hgt_t, i, 0).x; let b = textureLoad(hgt_t, i+vec2i(1, 0), 0).x; let c = textureLoad(hgt_t, i+vec2i(0, 1), 0).x; let d = textureLoad(hgt_t, i+vec2i(1, 1), 0).x; return mix(mix(a, b, u.x), mix(c, d, u.x), u.y); }
@vertex fn land_vs(@builtin(vertex_index) v: u32, @builtin(instance_index) t: u32) -> L {
  let q = v/6u; let k = v % 6u; let w = N+2u; var g = vec2u(q % w, q/w); g += vec2u(u32(k == 1u || k == 2u || k == 4u), u32(k == 2u || k == 4u || k == 5u)); let c = clamp(vec2i(g)-1, vec2i(0), vec2i(i32(N))); let skirt = g.x == 0u || g.y == 0u || g.x == w || g.y == w;
  let p = vec2f(f32(t % 27u), f32(t/27u))*256.-vec2f(3584., 3072.)+vec2f(c)*256./f32(N); var o: L; o.p = p; o.rel = vec3f(p, hgt(p)-select(.12, 7., skirt))-f.eye.xyz; o.pos = f.vp*vec4f(o.rel, 1.); return o;
}
@fragment fn land_fs(v: L) -> @location(0) vec4f {
  let s = vec2f(6912., 6400.); let uv = (v.p+vec2f(3584., 3072.))/s; var c = textureSample(top_t, clamp_s, uv).rgb; let e = 4.; let n = normalize(vec3f(hgt(v.p-vec2f(e, 0.))-hgt(v.p+vec2f(e, 0.)), hgt(v.p-vec2f(0., e))-hgt(v.p+vec2f(0., e)), 2.*e));
  c *= mix(.85, 1.15, nz(v.p, .11).y)*mix(.9, 1.1, nz(v.p, .9).x); if f.opt.x > .5 { c = vec3f(dot(c, vec3f(.3, .5, .2)))*.9; } return show(haze(light(Surf(c, n, .95, 0., .3, 1.), v.rel, n, v.pos.xy), v.rel));
}
