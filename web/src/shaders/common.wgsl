diagnostic(off, derivative_uniformity);
// Общее для всех проходов: кадр, материалы, небо, свет, тени, вывод на экран.
struct Frame {
  vp: mat4x4f,            // камера стоит в начале координат
  inv: mat4x4f,
  eye: vec4f,             // место камеры, время
  sun: vec4f,             // откуда светит солнце, 1 = тени включены
  sun_c: vec4f, sky_c: vec4f, gnd_c: vec4f, hor: vec4f, zen: vec4f,
  sx: vec4f, sy: vec4f,   // оси карты теней
  sh: array<vec4f, 3>,    // сдвиг камеры от центра карты и половина её стороны
  opt: vec4f,             // раскраска по обмеру, выбранный дом, плотность дымки, облака
  scr: vec4f,
}
struct Chunk { o: vec3f, kind: u32, s: vec3f, quad: u32 }
struct Mat { tint: vec3f, dim: f32, col: f32, nor: f32, inv: f32, ns: f32, metal: f32, rough: f32, flag: f32, vcol: f32 }

@group(0) @binding(0) var<uniform> f: Frame;
@group(0) @binding(1) var<storage, read> chunks: array<Chunk>;
@group(0) @binding(2) var<storage, read> mats: array<Mat>;
@group(0) @binding(3) var col_t: texture_2d_array<f32>;
@group(0) @binding(4) var nor_t: texture_2d_array<f32>;
@group(0) @binding(5) var noise_t: texture_2d<f32>;
@group(0) @binding(6) var samp: sampler;
@group(0) @binding(7) var<storage, read> status: array<u32>;
@group(0) @binding(8) var top_t: texture_2d<f32>;
@group(0) @binding(9) var hgt_t: texture_2d<f32>;
@group(0) @binding(10) var clamp_s: sampler;
@group(1) @binding(0) var sh_t: texture_depth_2d_array;
@group(1) @binding(1) var sh_s: sampler_comparison;

const PI = 3.14159265;
// Небо в тени: у съёмки баланс белого, тень серая, а не синяя.
fn skc() -> vec3f { return mix(vec3f(dot(f.sky_c.rgb, vec3f(.3, .5, .2))), f.sky_c.rgb, 0.35)*1.2; }
// Свет от всего неба на предметы: в съёмке 2025 солнце за облаками, тени мягкие и почти без синевы.
fn amb_sky() -> vec3f { return mix(vec3f(dot(f.sky_c.rgb, vec3f(.3, .5, .2))), f.sky_c.rgb, 0.10)*1.30; }
fn amb_gnd() -> vec3f { return f.gnd_c.rgb*1.12; }
const SUN = 0.52;
fn sat(x: f32) -> f32 { return clamp(x, 0., 1.); }
fn sst(v: f32, a: f32, b: f32) -> f32 { let t = clamp((v-a)/(b-a), 0., 1.); return t*t*(3.-2.*t); }   // MapRange SMOOTHSTEP, a может быть больше b
fn lin(c: vec3f) -> vec3f { return select(pow((c+.055)/1.055, vec3f(2.4)), c/12.92, c <= vec3f(.04045)); }
fn oct(a: vec2f) -> vec3f { var n = vec3f(a, 1.-abs(a.x)-abs(a.y)); let t = max(-n.z, 0.); n.x += select(t, -t, n.x >= 0.); n.y += select(t, -t, n.y >= 0.); return normalize(n); }
fn unoct(v: u32) -> vec3f { return oct(unpack4x8snorm(v).xy); }
// шум: s сколько клеток на метр, как Scale у шума в Blender
fn nz(p: vec2f, s: f32) -> vec4f { return textureSample(noise_t, samp, p*s/8.); }

fn sky(d: vec3f, clouds: bool) -> vec3f {
  let h = max(d.z, 0.); var c = mix(f.hor.rgb, f.zen.rgb, pow(h, .42));
  let m = max(dot(d, f.sun.xyz), 0.); c += f.sun_c.rgb*(pow(m, 6.)*.035+pow(m, 90.)*.08);
  if clouds && d.z > .015 {
    let q = d.xy/(d.z+.12)*1.15+f.eye.w*vec2f(.0016, .0007); let a = textureSampleLevel(noise_t, samp, q*.11, 0.); let b = textureSampleLevel(noise_t, samp, q*.43, 0.);
    let n = a.x*.68+b.y*.32; let k = sst(n, .50, .66)*sst(d.z, .015, .14)*f.opt.w; let lit = sst(n-textureSampleLevel(noise_t, samp, q*.11+f.sun.xy*.02, 0.).x*.68-b.y*.32, -.05, .06);
    c = mix(c, mix(skc()*1.05, f.sun_c.rgb*.30+skc()*.9, lit), k*.88);
  }
  return c;
}

fn shadow(rel: vec3f, n: vec3f, px: vec2f) -> f32 {
  if f.sun.w < .5 { return 1.; }
  let dither = fract(52.9829189*fract(dot(px, vec2f(.06711056, .00583715))))*.06;
  for (var c = 0; c < 3; c++) {
    let s = f.sh[c]; let tex = s.w*2./2048.; let p = rel+n*tex*1.6+f.sun.xyz*tex*.6; let q = vec2f(dot(f.sx.xyz, p)+s.x, dot(f.sy.xyz, p)+s.y)/s.w;
    if max(abs(q.x), abs(q.y)) < .985-dither {
      let uv = vec2f(q.x, -q.y)*.5+.5; let d = .5-(dot(f.sun.xyz, p)+s.z)/(2.*(s.w+350.)); var a = 0.;
      for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) { a += textureSampleCompareLevel(sh_t, sh_s, uv+vec2f(f32(x), f32(y))*(1.1/2048.), c, d); } }
      return a/9.;
    }
  }
  return 1.;
}

struct Surf { alb: vec3f, n: vec3f, rough: f32, metal: f32, spec: f32, ao: f32 }
fn light(s: Surf, rel: vec3f, geo: vec3f, px: vec2f) -> vec3f {
  let v = -normalize(rel); let nl = dot(s.n, f.sun.xyz); let sh = select(0., shadow(rel, geo, px), nl > 0. && dot(geo, f.sun.xyz) > -.05); let up = s.n.z*.5+.5;
  let amb = mix(amb_gnd(), amb_sky(), up)*s.ao; let f0 = mix(vec3f(.04*s.spec), s.alb, s.metal); var c = s.alb*(1.-s.metal)*(amb+f.sun_c.rgb*SUN*max(nl, 0.)*sh);
  let h = normalize(v+f.sun.xyz); let nh = max(dot(s.n, h), 0.); let nv = max(dot(s.n, v), .02); let a = max(s.rough*s.rough, .003); let a2 = a*a; let dd = nh*nh*(a2-1.)+1.; let k = a*.5+.01;
  let fr = f0+(1.-f0)*pow(1.-max(dot(v, h), 0.), 5.); c += fr*f.sun_c.rgb*SUN*.45*(a2/(PI*dd*dd))*max(nl, 0.)/(4.*(nv*(1.-k)+k)*(max(nl, .02)*(1.-k)+k))*sh;
  let r = reflect(-v, s.n); let env = mix(sky(normalize(vec3f(r.xy, max(r.z, .02))), false), amb, sst(s.rough, .1, .6)); let fe = f0+(max(vec3f(1.-s.rough), f0)-f0)*pow(1.-nv, 5.);
  return c+env*fe*select(.45, 1., r.z > 0.)*s.ao*mix(1., mix(.35, .75, s.metal), sst(s.rough, .35, .75));
}

fn haze(c: vec3f, rel: vec3f) -> vec3f {
  let d = length(rel); let v = rel/max(d, .01); let k = 1.-exp(-pow(d*f.opt.z, 1.25)*exp(-max(f.eye.z+rel.z*.5-60., 0.)*.0022)); let m = pow(max(dot(v, f.sun.xyz), 0.), 5.);
  return mix(c, f.hor.rgb*.92+f.sun_c.rgb*m*.05, k);
}

// AgX, как в сцене Blender. На выходе готовые значения экрана.
fn show(x: vec3f) -> vec4f {
  let m = mat3x3f(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104);
  let w = mat3x3f(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116);
  var v = clamp((log2(max(m*x, vec3f(1e-10)))+12.47393)/16.5, vec3f(0.), vec3f(1.)); let a = v*v; let b = a*a;
  v = 15.5*b*a-40.14*b*v+31.96*b-6.868*a*v+.4298*a+.1191*v-.00232;
  let l = dot(v, vec3f(.2126, .7152, .0722)); v = l+(pow(max(v, vec3f(0.)), vec3f(1.22))*1.05-l)*.94;
  v = clamp(w*v, vec3f(0.), vec3f(1.)); v = mix(v, v*v*(3.-2.*v), 0.45); let y = dot(v, vec3f(.3, .59, .11)); return vec4f(clamp(mix(vec3f(y), v, 1.0), vec3f(0.), vec3f(1.)), 1.);
}
