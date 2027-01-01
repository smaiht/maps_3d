// Дома, заборы, земля, дороги, вода: одни и те же вершины, разные поверхности.
struct In { @location(0) p: vec4u, @location(1) n: u32, @location(2) uv: vec2f, @location(3) c: vec4f, @builtin(instance_index) i: u32 }
struct V { @invariant @builtin(position) pos: vec4f, @location(0) rel: vec3f, @location(1) n: vec3f, @location(2) uv: vec2f, @location(3) c: vec4f, @location(4) @interpolate(flat) m: u32, @location(5) @interpolate(flat) h: u32 }

fn place(v: In) -> vec3f { let k = chunks[v.i]; return (k.o-f.eye.xyz)+vec3f(v.p.xyz)*k.s; }
@vertex fn vs(v: In) -> V {
  var o: V; o.rel = place(v); o.pos = f.vp*vec4f(o.rel, 1.); o.n = unoct(v.n); o.uv = v.uv; o.c = v.c; o.m = v.p.w; o.h = v.n >> 16u; return o;
}

fn bump(n: vec3f, rel: vec3f, uv: vec2f, s: vec2f) -> vec3f {     // касательные из производных
  let a = dpdx(rel); let b = dpdy(rel); let c = dpdx(uv); let d = dpdy(uv); let u = cross(b, n); let w = cross(n, a); let t = u*c.x+w*d.x; let q = u*c.y+w*d.y; let k = 1./sqrt(max(max(dot(t, t), dot(q, q)), 1e-20));
  return normalize(n+(t*s.x+q*s.y)*k);
}

fn paint(b: vec3f, h: u32) -> vec3f {                               // раскраска: что обмерено, что только осмотрено
  if f.opt.x < .5 { return b; }
  let g = vec3f(dot(b, vec3f(.3, .5, .2))); if h == 0u { return g*.8; }
  let s = status[h]; let k = select(select(vec3f(.75, .12, .07), vec3f(.85, .55, .06), s == 1u), vec3f(.10, .55, .16), s == 2u); return mix(g, k, .72);
}

fn surface(v: V, m: Mat, t: vec4f, nt: vec4f, geo: vec3f) -> Surf {
  var s: Surf; let vc = lin(v.c.rgb); var c = m.tint*m.dim; if m.col >= 0. { c *= t.rgb; } if m.vcol > .5 { c *= vc; }
  c *= mix(.88, 1.05, sst(nz((v.rel+f.eye.xyz).xy+v.rel.z*.7, .35).x, .3, .7)); s.n = geo; s.rough = m.rough; s.metal = m.metal*.25; s.spec = 1.; s.ao = 1.;
  if m.nor >= 0. { s.n = bump(geo, v.rel, v.uv, (nt.xy*2.-1.)*m.ns); if m.rough < 0. { s.rough = nt.z; } }
  if m.metal > .1 { s.rough = clamp(s.rough*.3+.62, 0., 1.); c *= 1.35; }
  if m.flag == 2. { let g = abs(fract(v.uv/vec2f(.42, .5))-.5); c = mix(vec3f(.022, .026, .032), vec3f(.55, .53, .50), f32(g.x < .06 || g.y < .05)); s.rough = .12; }
  if m.flag == 7. { let r = sst(sin(v.uv.y*1.5*7.4)+(nz(v.uv*1.5, 5.).x-.5)*1.6, -.15, .35); c = mix(c*.75, mix(vec3f(.055, .10, .018), vec3f(.15, .22, .05), nz(v.uv, 1.3).y), r); }
  if m.flag == 9. {                                                 // каждая доска своего тона: серые некрашеные пёстрые, крашеные почти ровные
    let b = v.uv.y*16.; let id = floor(b)+.5; let h1 = fract(sin(id*12.9898)*43758.5453); let h2 = fract(sin(id*78.233+3.1)*24634.6345); let hi = max(vc.r, max(vc.g, vc.b)); let st = (hi-min(vc.r, min(vc.g, vc.b)))/max(hi, .001);
    let k = mix(.62, .16, sst(st, .35, .75))*mix(.14, 1., sst(hi, .42, .26))*sst(fwidth(b), 1.1, .35); c *= 1.+(h1-.5)*k; c *= mix(vec3f(1.), mix(vec3f(1.14, .98, .80), vec3f(.90, .99, 1.08), h2), k);
  }
  s.alb = paint(c, v.h); return s;
}

@fragment fn solid(v: V) -> @location(0) vec4f {
  let m = mats[v.m]; let uv = vec2f(v.uv.x, -v.uv.y); let t = textureSample(col_t, samp, uv, i32(max(m.col, 0.))); let nt = textureSample(nor_t, samp, uv, i32(max(m.nor, 0.)));
  var geo = normalize(v.n); if dot(geo, v.rel) > 0. { geo = -geo; }
  var s = surface(v, m, t, nt, geo); var c: vec3f;
  if m.flag == 1. {                                                 // стекло: за ним занавески из атласа, спереди отражение неба
    let d = normalize(v.rel); let r = reflect(d, geo); let fr = .05+.95*pow(1.-max(dot(-d, geo), 0.), 5.); let sh = shadow(v.rel, geo, v.pos.xy); let am = mix(f.gnd_c.rgb, skc(), .6);
    let up = sky(normalize(vec3f(r.xy, abs(r.z)+.02)), true)*select(.35, 1., r.z > -.05); c = paint(t.rgb, v.h)*(am*.34+f.sun_c.rgb*max(dot(geo, f.sun.xyz), 0.)*sh*.16)+up*max(fr, .14)+f.sun_c.rgb*pow(max(dot(r, f.sun.xyz), 0.), 900.)*sh*6.;
  } else { c = light(s, v.rel, geo, v.pos.xy); if m.flag == 3. { c += s.alb*.6; } }
  if v.h != 0u && f32(v.h) == f.opt.y { c = c*1.12+vec3f(.05, .09, .14)*(.6+.4*sin(f.eye.w*4.)); }
  return show(haze(c, v.rel));
}

@fragment fn alpha(v: V) -> @location(0) vec4f {                    // штакетник, сетка, прутья
  let m = mats[v.m]; let uv = vec2f(v.uv.x, -v.uv.y); let t = textureSample(col_t, samp, uv, i32(max(m.col, 0.))); var geo = normalize(v.n); if dot(geo, v.rel) > 0. { geo = -geo; }
  let far = sst(length(fwidth(uv)), .04, .25); let a = mix(sat((t.a-.5)/max(fwidth(t.a), .001)+.5), t.a, far); if a < .06 { discard; }
  let s = surface(v, m, vec4f(t.rgb, 1.), vec4f(.5, .5, 1., 1.), geo); return vec4f(show(haze(light(s, v.rel, geo, v.pos.xy), v.rel)).rgb, a);
}

// ------------------------------------------------------------------ земля
fn tx(l: i32, p: vec2f) -> vec3f { let c = textureSample(col_t, samp, vec2f(p.x, -p.y), l).rgb; return select(c, c*vec3f(0.60, 0.60, 0.26), l == GRASS); }
const GRASS = 0; const SOIL = 1; const GRAVEL = 2; const SAND = 3; const ASPHALT = 4; const CONCRETE = 5; const PAVERS = 6; const BOARDS = 7;

@fragment fn ground(v: V) -> @location(0) vec4f {
  let p = (v.rel+f.eye.xyz).xy; let geo = normalize(v.n); let a1 = nz(p, .021); let a2 = nz(p, .11); let a3 = nz(p, .9); let n1 = a1.x; let n2 = a2.y; let n3 = a3.z; let w = v.c;
  let r = vec2f(p.x*.6216-p.y*.7833, p.x*.7833+p.y*.6216); let gr = mix(tx(GRASS, p/2.), tx(GRASS, r/3.7), sst(nz(p, .45).w, .42, .58)); let so = tx(SOIL, p/1.5);
  let dry = gr*vec3f(.76, .75, .43); let tall = gr*vec3f(.50, .59, .30); let soil = so*vec3f(1.65, 1.42, 1.18);
  var c = mix(gr*vec3f(.60, .67, .33), mix(tall, dry, sst(n1*.6+n2*.4, .50, .68)), w.w);
  c = mix(c, soil, w.x*sst(n2*.55+n3*.45, .46, .60)*.85); c = mix(c, mix(gr*vec3f(.55, .50, .36), so*vec3f(1.3, 1.1, .9), sst(n3, .45, .62)), w.y);
  let sd = mix(tx(SAND, p/3.), tx(GRAVEL, p/3.), sst(n2, .42, .6))*vec3f(.62, .60, .55); c = mix(c, sd*vec3f(.72, .62, .50), w.z*sst(n2+w.z*.5+(nz(p, 3.7).x-.5)*.6, .62, .84));
  let verge = mix(so*vec3f(1.2, 1.24, 1.12), tx(GRAVEL, p/2.2)*vec3f(.44, .42, .39), sst(n3, .4, .65)); let n4 = nz(p, 3.7).x; c = mix(c, verge*vec3f(0.54, 0.50, 0.42), sst(v.uv.x-(n3*.35+n2*.3+n4*.35-.5)*1.7, 1.0, .40)*.9);
  c = mix(c, mix(soil, sd, .4), sst(geo.z+(n3-.5)*.18, .60, .46)); c *= mix(.84, 1.12, sst(n1, .3, .7));
  if f.opt.x > .5 { c = vec3f(dot(c, vec3f(.3, .5, .2)))*.9; }
  let g = nz(p, 2.3); let n = normalize(geo+vec3f(g.xy-.5, 0.)*.55*sst(length(v.rel), 60., 5.)); return show(haze(light(Surf(c, n, .95, 0., .35, 1.), v.rel, geo, v.pos.xy), v.rel));
}

@fragment fn road(v: V) -> @location(0) vec4f {
  let p = (v.rel+f.eye.xyz).xy; let geo = normalize(v.n); let n1 = nz(p, .16).x; let n2 = nz(p, 1.7).y; let d = v.uv.x; let e = v.uv.y; let r = vec2f(p.x*.8253-p.y*.5646, p.x*.5646+p.y*.8253); let mxr = sst(nz(p, .3).z, .4, .6);
  let g3 = nz(p, .55).z; let g4 = nz(p, .035).w; let g5 = nz(p, .0042).x; let so = tx(SOIL, p/1.5); let gv = tx(GRAVEL, p/2.2); let gr = tx(GRASS, p*.5); let k = v.m; var c: vec3f; var pud = 0.; var rough = .92;
  let as1 = tx(ASPHALT, p/2.5); let as2 = tx(ASPHALT, r/3.42); let on = sst(e, .30, .12); let cm = nz(p, .06).y; let pt = nz(p, .05).z; let crk = nz(p+(nz(p, .8).xy-.5)*3., .22);
  let co = mix(tx(CONCRETE, p/2.), tx(CONCRETE, r/2.74), mxr); let pv = tx(PAVERS, p/2.); let bo = tx(BOARDS, p/2.4); let sa = tx(SAND, p/3.);
  if k == 2u || k == 10u {                                           // асфальт: трещины, заплаты, пыль с обочины
    c = mix(as1, as2, mxr)*vec3f(.48, .48, .48)*mix(.78, 1.18, sst(n1, .3, .7)); let ck = sst(abs(crk.x-.5), .008, .0015)*sst(cm, .5, .62); c = mix(c, vec3f(.03), ck*.75); c = mix(c, c*.84, sst(pt, .60, .605));
    let du = sst(e+(n1*.6+n2*.4-.5)*3.4, -1.35, .15)*select(sst(e, .30, .12), 0., k == 10u); let nar = sst(d-e, 2.0, 1.4)*sst(e, 1.2, .2); c = mix(c, so*vec3f(1.0, 1.0, .92), du*mix(.78, .30, nar)); c *= mix(1., .78, nar); rough = .86;
    let old = sst(d-e, 3.6, 2.7)*sst(e, 1.2, .2); c = mix(c, c*vec3f(1.08, 1.06, 1.03)*mix(.80, 1.24, nz(p, 9.).x)+so*vec3f(.085, .082, .070)*(.5+n2), max(old, sst(e, .3, 1.2)*.8));   // узкие жилые улицы: старый асфальт выцвел и в песке
  } else if k == 6u || k == 8u {                                     // щебёнка и грунтовка: колеи, сырые места, лужи, трава по краю
    let d2 = d+(n1-.5)*1.7; let b1 = sst(abs(d2-.85), .52, .18); let b2 = sst(abs(d2-2.25), .5, .175)*.65; let rut = max(b1, b2)*on; let st = gv*mix(vec3f(.62, .55, .44), vec3f(.68, .64, .56), sst(g5, .50, .57));
    c = mix(so*vec3f(2.10, 2.10, 1.85), st, sat(mix(.30, .85, sst(g5, .50, .57))+(n2-.5)*1.6-rut*.28)); c *= mix(.86, 1.12, sst(n1, .3, .7))*mix(1.08, .74, rut);
    let wet = sst(g4, .50, .62)*on; c = mix(c, c*vec3f(.52, .47, .42), wet*.85); let inn = sst(e, -.30, -.75)*on; let lv = g3*.62+n1*.22+rut*.085+wet*.085; c = mix(c, c*vec3f(.42, .38, .34), sst(lv, .62, .71)*inn*.6); pud = sst(lv, .745, .748)*inn;
    if k == 8u { c = mix(c, gr*vec3f(1., 1., .75), sst(n2*.5+n1*.5, .56, .64)*.8); c = mix(c, gr*vec3f(.58, .72, .42), sst(d, .62, .30)*on*sst(n2, .36, .5)); }
    let n6 = nz(p, 4.3).x; c = mix(c, gr*vec3f(.47, .63, .34), sst(e+(n2*.35+g3*.35+n6*.3-.5)*1.9, -.34, .04)*on*.92);
  } else if k == 14u || k == 17u { c = gv*select(vec3f(.74, .66, .54), vec3f(.9, .92, .95)*.6, k == 17u)*mix(.75, 1.2, sst(n1, .3, .7)); }
  else if k == 16u { c = (so*.35+tx(SOIL, r/2.3)*.35+tx(SOIL, p/5.3)*.30)*vec3f(2.10, 2.12, 1.95)*mix(.76, 1.20, sst(n1, .3, .7)); c = mix(c, gr*vec3f(.50, .58, .32), sst(n2*.5+g3*.3+nz(p, 5.1).x*.2, .60, .70)*.55); }
  else if k == 3u || k == 9u || k == 11u { c = co*vec3f(.94, .93, .90)*mix(.85, 1.12, sst(n1, .3, .7)); }
  else if k == 4u || k == 12u { c = pv*vec3f(.60, .57, .54)*mix(.85, 1.12, sst(n1, .3, .7)); }
  else if k == 5u || k == 13u { c = bo*vec3f(.42, .36, .28); }
  else if k == 7u || k == 15u { c = sa*mix(.9, 1.08, sst(n1, .3, .7)); }
  else { let z = (v.rel+f.eye.xyz).z; c = mix(sa*vec3f(.42, .42, .36), sa*vec3f(.55, .50, .42), sst(z+(n2-.5)*.25, 50.92, 51.30)); }
  if f.opt.x > .5 { c = vec3f(dot(c, vec3f(.3, .5, .2)))*.9; }
  let g = nz(p, 3.1); let n = normalize(geo+vec3f(g.xy-.5, 0.)*mix(.45, 0., pud)*sst(length(v.rel), 45., 4.)); let s = Surf(c*0.64, n, mix(rough, .05, pud), 0., mix(.5, 1., pud), 1.); return show(haze(light(s, v.rel, geo, v.pos.xy), v.rel));
}

@fragment fn water(v: V) -> @location(0) vec4f {
  let p = (v.rel+f.eye.xyz).xy; let t = f.eye.w; let d = length(v.rel); let a = nz(p+vec2f(t*.35, t*.12), .55); let b = nz(p-vec2f(t*.1, t*.3), .13); let fade = 1./(1.+d*.012);
  let n = normalize(vec3f((a.xy-.5)*.16*fade+(b.zw-.5)*.10, 1.)); let q = v.rel/d; let r = reflect(q, n); let fr = .02+.98*pow(1.-max(dot(-q, n), 0.), 5.); let sh = shadow(v.rel, vec3f(0., 0., 1.), v.pos.xy);
  var c = vec3f(.030, .036, .026)*(skc()+f.sun_c.rgb*max(f.sun.z, 0.)*sh*.6); c = mix(c, sky(normalize(vec3f(r.xy, max(r.z, .03))), true), fr); c += f.sun_c.rgb*pow(max(dot(r, f.sun.xyz), 0.), 260.)*1.6*sh; return show(haze(c, v.rel));
}

// ------------------------------------------------------------------ карта теней
struct S { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) @interpolate(flat) m: u32 }
struct Sun { sx: vec4f, sy: vec4f, sz: vec4f, c: vec4f }              // оси, центр карты и половина стороны
@group(2) @binding(0) var<uniform> su: Sun;
fn drop(p: vec3f) -> vec4f { return vec4f(dot(su.sx.xyz, p)/su.c.w, dot(su.sy.xyz, p)/su.c.w, .5-dot(su.sz.xyz, p)/(2.*(su.c.w+350.)), 1.); }
@vertex fn sh_vs(v: In) -> S { let k = chunks[v.i]; var o: S; o.pos = drop((k.o-su.c.xyz)+vec3f(v.p.xyz)*k.s); o.uv = v.uv; o.m = v.p.w; return o; }
@fragment fn sh_fs(v: S) { if textureSample(col_t, samp, vec2f(v.uv.x, -v.uv.y), i32(max(mats[v.m].col, 0.))).a < .45 { discard; } }
