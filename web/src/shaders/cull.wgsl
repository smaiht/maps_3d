struct Cull { pl: array<vec4f, 6>, eye: vec4f, lod: vec4f, n: u32, mode: u32, np: u32, far: f32 }
struct Arg { count: u32, inst: atomic<u32>, first: u32, base: i32, zero: u32 }
@group(0) @binding(0) var<uniform> c: Cull;
@group(0) @binding(1) var<storage, read> trees: array<vec4u>;
@group(0) @binding(2) var<storage, read_write> args: array<Arg>;
@group(0) @binding(3) var<storage, read_write> vis: array<u32>;
const CAP = array<u32, 3>(512u, 2048u, 8192u); const AT = array<u32, 3>(0u, 512u, 2560u);
@compute @workgroup_size(128) fn main(@builtin(global_invocation_id) g: vec3u) {
  if g.x >= c.n { return; }
  let q = trees[g.x]; let h = f32(q.w & 255u)/6.; let p = bitcast<vec3f>(q.xyz)-c.eye.xyz; let m = p+vec3f(0., 0., h*.5); let r = h*.72;
  for (var i = 0u; i < c.np; i++) { if dot(c.pl[i].xyz, m)+c.pl[i].w < -r { return; } }
  let d = length(m)*10./max(h, 4.); if length(p) > c.far { return; }
  var l = 3u; if d < c.lod.x { l = 0u; } else if d < c.lod.y { l = 1u; } else if d < c.lod.z { l = 2u; }
  let k = min((q.w >> 16u) & 255u, 7u);
  if l < 3u { let b = k*3u+l; let i = atomicAdd(&args[b].inst, 1u); if i < CAP[l] { vis[k*10752u+AT[l]+i] = g.x; return; } atomicSub(&args[b].inst, 1u); }
  vis[86016u+atomicAdd(&args[24].inst, 1u)] = g.x;
}
