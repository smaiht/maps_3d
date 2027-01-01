// Деревья: положение всех лежит в видеопамяти, кого рисовать и насколько подробно, решает вычислительный проход.
@group(2) @binding(0) var<storage, read> trees: array<vec4u>;        // x y z и четыре байта: высота, поворот, порода, случайное
@group(2) @binding(1) var<storage, read> vis: array<u32>;
@group(2) @binding(2) var<uniform> kinds: array<vec4f, 9>;          // половина ширины, низ, верх, ветер
struct Ti { @location(0) p: vec4u, @location(1) n: u32, @location(2) uv: vec2f, @location(3) c: vec4f, @builtin(instance_index) i: u32 }
struct Tv { @builtin(position) pos: vec4f, @location(0) rel: vec3f, @location(1) n: vec3f, @location(2) uv: vec2f, @location(3) @interpolate(flat) m: u32, @location(4) s: vec3f }
struct Tree { p: vec3f, h: f32, c: vec2f, kind: u32, rnd: f32 }
fn tree(i: u32) -> Tree { let q = trees[vis[i]]; var t: Tree; t.p = bitcast<vec3f>(q.xyz); t.h = f32(q.w & 255u)/6.; let a = f32((q.w >> 8u) & 255u)/255.*6.28318; t.c = vec2f(cos(a), sin(a)); t.kind = (q.w >> 16u) & 255u; t.rnd = f32(q.w >> 24u)/255.; return t; }
fn turn(v: vec3f, c: vec2f) -> vec3f { return vec3f(v.x*c.x-v.y*c.y, v.x*c.y+v.y*c.x, v.z); }
fn unbox(p: vec4u) -> vec3f { return vec3f(-1., -1., -.25)+vec3f(p.xyz)*(2./65535.); }
fn leafy(i: u32) -> bool { return mats[i].flag == 5.; }

@vertex fn vs(v: Ti) -> Tv {
  let t = tree(v.i); var q = unbox(v.p); let up = max(q.z, 0.); var w = turn(q, t.c)*t.h; let ph = f.eye.w*1.1+t.p.x*.13+t.p.y*.17; w += vec3f(sin(ph), cos(ph*.8), 0.)*up*up*t.h*.0045; if leafy(v.p.w) { w += sin(vec3f(ph*3.1+q.x*40., ph*2.7+q.y*40., ph*3.7+q.z*30.))*.012; }
  var o: Tv; o.rel = t.p-f.eye.xyz+w; o.pos = f.vp*vec4f(o.rel, 1.); o.n = turn(unoct(v.n), t.c); o.uv = v.uv; o.m = v.p.w; o.s = vec3f(t.rnd, up, select(length(q.xy)/max(kinds[t.kind].x, .01), up*1.3+.15, t.kind == 8u)); return o;
}
fn berry(t: vec3f) -> vec3f { return t*mix(vec3f(1.), vec3f(.62, .86, .42), sst(t.r-t.g*1.5, .03, .14)); }   // ягоды рябины темнее, чем на рисунке
fn leaf_c(m: Mat, t: vec3f, rnd: f32) -> vec3f { return berry(t)*0.55*m.tint*mix(.82, 1.12, rnd)*mix(vec3f(1.), vec3f(1.12, 1.02, .8), fract(rnd*7.3)*.6); }
@fragment fn fs(v: Tv) -> @location(0) vec4f {
  let m = mats[v.m]; let uv = vec2f(v.uv.x, -v.uv.y); let t = textureSample(col_t, samp, uv, i32(max(m.col, 0.))); var a = 1.; var c = t.rgb*m.dim*m.tint; var n = normalize(v.n);
  if m.flag == 5. {
    let fn_ = cross(dpdx(v.rel), dpdy(v.rel)); let edge = abs(dot(fn_, v.rel))/max(length(fn_)*length(v.rel), 1e-9);                              // веточка ребром к глазу тает, а не тянется полосой
    a = sat((t.a-.42)/max(fwidth(t.a), .02)+.5)*sst(edge, .14, .42); if a < .05 { discard; }
    c = leaf_c(m, t.rgb, v.s.x); let l = max(dot(n, f.sun.xyz)*.55+.45, 0.); let sh = shadow(v.rel, n*2., v.pos.xy); let ao = mix(.62, 1., sat(v.s.z*.85+.15))*mix(.90, 1., v.s.y); let back = pow(max(dot(normalize(v.rel), f.sun.xyz), 0.), 3.)*.8;
    c = c*(mix(amb_gnd(), amb_sky(), n.z*.35+.65)*vec3f(1.58, 1.55, 2.05)*ao+f.sun_c.rgb*.74*sh*(l*.85*ao+back*vec3f(1.1, 1.15, .5)));
  } else { if m.flag == 6. { c *= mix(vec3f(.78, .72, .68), vec3f(1.75, .95, .52), sst(v.s.y, .16, .42)); } else if m.flag == 8. { c *= mix(vec3f(.24, .22, .19), vec3f(.80, .79, .76), sst(v.s.y+(nz(vec2f(v.rel.x+f.eye.x+v.rel.y+f.eye.y, v.rel.z+f.eye.z), 1.3).x-.5)*.09, .05, .16)); } else { c *= .78; } if dot(n, v.rel) > 0. { n = -n; } c = light(Surf(c, n, .95, 0., .3, .8), v.rel, n, v.pos.xy); }
  if f.opt.x > .5 { c = mix(c, vec3f(dot(c, vec3f(.3, .5, .2))), .8); }
  return vec4f(show(haze(c, v.rel)).rgb, a);
}

// Дальние: плоская картинка, снятая с восьми сторон при запуске
@group(3) @binding(0) var imp_c: texture_2d<f32>;
@group(3) @binding(1) var imp_n: texture_2d<f32>;
struct Iv { @builtin(position) pos: vec4f, @location(0) rel: vec3f, @location(1) uv: vec2f, @location(2) @interpolate(flat) rnd: f32, @location(3) @interpolate(flat) rot: vec2f, @location(4) z: f32 }
fn corner(i: u32) -> vec2f { return vec2f(f32(i == 1u || i == 2u || i == 4u), f32(i == 2u || i == 4u || i == 5u)); }
fn card(t: Tree, d: vec2f, vi: u32) -> array<vec3f, 2> {              // d: горизонтально на камеру; место угла и координаты в атласе
  let q = corner(vi); let k = kinds[t.kind]; let s = vec2f(-d.y, d.x); let w = vec3f(s*(q.x*2.-1.)*k.x, mix(k.y, k.z, q.y))*t.h; let a = atan2(d.y, d.x)-atan2(t.c.y, t.c.x); let sl = (i32(round(a/6.28318*8.))+16) % 8;
  return array<vec3f, 2>(w, vec3f((f32(sl)+q.x*.98+.01)/8., (f32(t.kind)+1.-q.y*.98-.01)/9., q.y));
}
@vertex fn imp_vs(@builtin(vertex_index) vi: u32, @builtin(instance_index) i: u32) -> Iv {
  let t = tree(i); let b = t.p-f.eye.xyz; let d = normalize(-b.xy+vec2f(1e-4)); let c = card(t, d, vi); var o: Iv; o.rel = b+c[0]; o.pos = f.vp*vec4f(o.rel, 1.); o.uv = c[1].xy; o.rnd = t.rnd; o.rot = t.c; o.z = c[1].z; return o;
}
@fragment fn imp_fs(v: Iv) -> @location(0) vec4f {
  let t = textureSample(imp_c, clamp_s, v.uv); let q = textureSample(imp_n, clamp_s, v.uv); let a = sat((t.a-.34)/max(fwidth(t.a), .08)+.5); if a < .06 { discard; }
  let n = normalize(turn(q.xyz*2.-1., v.rot)+vec3f(0., 0., .15)); var c = t.rgb*0.55/max(t.a, .2)*mix(.82, 1.12, v.rnd)*mix(vec3f(1.), vec3f(1.12, 1.02, .8), fract(v.rnd*7.3)*.6); let ao = mix(.55, 1., v.z);
  c = c*(mix(amb_gnd(), amb_sky(), n.z*.35+.65)*vec3f(1.58, 1.55, 2.05)*ao+f.sun_c.rgb*.74*shadow(v.rel, n*3., v.pos.xy)*(max(dot(n, f.sun.xyz)*.55+.45, 0.)*.85*ao+pow(max(dot(normalize(v.rel), f.sun.xyz), 0.), 3.)*.5*vec3f(1.1, 1.15, .5)));
  if f.opt.x > .5 { c = mix(c, vec3f(dot(c, vec3f(.3, .5, .2))), .8); } return vec4f(show(haze(c, v.rel)).rgb, a);
}

// Снимок породы для атласа
struct Shot { r: vec4f, k: vec4f }
@group(3) @binding(0) var<uniform> shot: Shot;
struct Bv { @builtin(position) pos: vec4f, @location(0) n: vec3f, @location(1) uv: vec2f, @location(2) @interpolate(flat) m: u32, @location(3) z: f32 }
@vertex fn bake_vs(@location(0) p: vec4u, @location(1) n: u32, @location(2) uv: vec2f, @location(3) c: vec4f) -> Bv {
  let q = unbox(p); let d = shot.r.xy; let x = dot(q.xy, vec2f(-d.y, d.x))/shot.k.x; let y = (q.z-shot.k.y)/(shot.k.z-shot.k.y)*2.-1.; var o: Bv; o.pos = vec4f(x*.98, y*.98, dot(q.xy, d)*.45+.5, 1.); o.n = unoct(n); o.uv = uv; o.m = p.w; o.z = q.z; return o;
}
struct Bo { @location(0) c: vec4f, @location(1) n: vec4f }
@fragment fn bake_fs(v: Bv) -> Bo {
  let m = mats[v.m]; let t = textureSampleLevel(col_t, samp, vec2f(v.uv.x, -v.uv.y), i32(max(m.col, 0.)), 2.); if m.flag == 5. && t.a < .35 { discard; } var c = berry(t.rgb)*m.tint*m.dim; if m.flag == 6. { c *= mix(vec3f(.78, .72, .68), vec3f(1.75, .95, .52), sst(v.z, .16, .42)); }
  var o: Bo; o.c = vec4f(c, 1.); o.n = vec4f(normalize(v.n)*.5+.5, 1.); return o;
}
