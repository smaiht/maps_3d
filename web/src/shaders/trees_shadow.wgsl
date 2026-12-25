struct Sun { sx: vec4f, sy: vec4f, sz: vec4f, c: vec4f }
@group(1) @binding(0) var<uniform> su: Sun;
fn drop(p: vec3f) -> vec4f { return vec4f(dot(su.sx.xyz, p)/su.c.w, dot(su.sy.xyz, p)/su.c.w, .5-dot(su.sz.xyz, p)/(2.*(su.c.w+350.)), 1.); }
struct Sv { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) @interpolate(flat) m: u32 }
@vertex fn sh_vs(v: Ti) -> Sv { let t = tree(v.i); var o: Sv; o.pos = drop(t.p-su.c.xyz+turn(unbox(v.p), t.c)*t.h); o.uv = v.uv; o.m = v.p.w; return o; }
@fragment fn sh_fs(v: Sv) { let m = mats[v.m]; if m.flag == 5. && textureSample(col_t, samp, vec2f(v.uv.x, -v.uv.y), i32(max(m.col, 0.))).a < .4 { discard; } }
struct Si { @builtin(position) pos: vec4f, @location(0) uv: vec2f }
@vertex fn sh_imp_vs(@builtin(vertex_index) vi: u32, @builtin(instance_index) i: u32) -> Si { let t = tree(i); let c = card(t, normalize(su.sz.xy+vec2f(1e-4)), vi); var o: Si; o.pos = drop(t.p-su.c.xyz+c[0]); o.uv = c[1].xy; return o; }
@fragment fn sh_imp_fs(v: Si) { if textureSample(imp_c, clamp_s, v.uv).a < .4 { discard; } }
