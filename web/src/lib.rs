//! Прогулка по Великому Устюгу. Страница качает файлы и рисует кнопки, всё остальное здесь.
mod camera;
mod city;
mod gpu;
mod sun;

use camera::{Camera, planes};
use city::{ALPHA, City, GROUND, Mesh, NX, NY, Piece, SLOTS, SOLID, WATER};
use glam::{DVec3, Mat4, Vec3, Vec4, vec4};
use gpu::*;
use sun::{Cascade, HALF, Sun};
use wasm_bindgen::prelude::*;
use wgpu::*;

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct Frame { vp: Mat4, inv: Mat4, eye: Vec4, sun: Vec4, sun_c: Vec4, sky_c: Vec4, gnd_c: Vec4, hor: Vec4, zen: Vec4, sx: Vec4, sy: Vec4, sh: [Vec4; 3], opt: Vec4, scr: Vec4 }

const KINDS: u32 = 9; // пород; те же числа в trees.wgsl и cull.wgsl
const BUCKETS: u32 = KINDS * 3 + 1;
const IMP: u32 = KINDS * 10752;
const CAP: [u32; 3] = [512, 2048, 8192];

/// Набор «кого из деревьев рисовать»: для экрана и для карты теней отдельный.
struct Pick { cull: Buffer, args: Buffer, vis: Buffer, comp: BindGroup, draw: BindGroup }
struct Forest { mesh: Mesh, n: u32, start: Vec<u32>, main: Pick, shade: Pick, imp_bg: BindGroup, pipe: ComputePipeline }

struct Pipes { solid: RenderPipeline, alpha: RenderPipeline, ground: RenderPipeline, road: RenderPipeline, water: RenderPipeline, sky: RenderPipeline, land: [RenderPipeline; 2], sh_solid: RenderPipeline, sh_alpha: RenderPipeline, tree: RenderPipeline, imp: RenderPipeline, sh_tree: RenderPipeline, sh_imp: RenderPipeline, bake: RenderPipeline }
struct Lay { tree: BindGroupLayout, imp: BindGroupLayout, shot: BindGroupLayout, comp: BindGroupLayout }

#[wasm_bindgen]
pub struct App {
    g: Gpu, cam: Camera, city: City, p: Pipes, lay: Lay,
    frame: Buffer, mats: Buffer, status: Buffer, col: Texture, nor: Texture, top: Texture, bg: BindGroup,
    main_bg: BindGroup, sun_buf: Buffer, sun_bg: BindGroup, sh_views: Vec<TextureView>, cas: [Cascade; 3],
    forest: Option<Forest>, hour: f32, time: f32, mode: f32, sel: u32, imaged: u32, stat: [f32; 6], trees_k: f32, layouts: BindGroupLayout, noise: TextureView, hgt: Option<TextureView>, samps: (Sampler, Sampler),
}

fn sbuf(dev: &Device, label: &str, size: u64, u: BufferUsages) -> Buffer { dev.create_buffer(&BufferDescriptor { label: Some(label), size, usage: u | BufferUsages::COPY_DST, mapped_at_creation: false }) }
fn bind(dev: &Device, l: &BindGroupLayout, r: &[BindingResource]) -> BindGroup {
    let e: Vec<_> = r.iter().enumerate().map(|(i, r)| BindGroupEntry { binding: i as u32, resource: r.clone() }).collect();
    dev.create_bind_group(&BindGroupDescriptor { label: None, layout: l, entries: &e })
}

/// Шейдер из модуля; у кадров без браузера можно подменить папкой USTYUG_SHADERS, чтобы подбирать свет без пересборки.
fn wgsl(name: &str, inside: &'static str) -> String {
    #[cfg(not(target_arch = "wasm32"))]
    if let Ok(d) = std::env::var("USTYUG_SHADERS") { return std::fs::read_to_string(format!("{d}/{name}")).expect("нет шейдера"); }
    let _ = name; inside.to_string()
}

/// Бесшовный шум четырьмя каналами: клетка 1/8 картинки, как шум Blender с масштабом 1.
fn noise() -> Vec<u8> {
    let n = 256usize;
    let h = |x: usize, y: usize, s: u32| { let mut a = (x as u32).wrapping_mul(374761393).wrapping_add((y as u32).wrapping_mul(668265263)).wrapping_add(s.wrapping_mul(2246822519)); a = (a ^ (a >> 13)).wrapping_mul(1274126177); ((a ^ (a >> 16)) & 65535) as f32 / 65535. };
    let mut out = vec![0u8; n * n * 4];
    for c in 0..4 {
        let mut v = vec![0f32; n * n];
        for o in 0..5u32 {
            let k = 8usize << o; let a = 0.55f32.powi(o as i32);
            for y in 0..n { for x in 0..n {
                let (fx, fy) = (x as f32 * k as f32 / n as f32, y as f32 * k as f32 / n as f32); let (i, j) = (fx as usize, fy as usize); let s = |t: f32| t * t * (3. - 2. * t); let (u, w) = (s(fx.fract()), s(fy.fract())); let q = |a: usize, b: usize| h(a % k, b % k, c * 31 + o);
                v[y * n + x] += a * ((q(i, j) * (1. - u) + q(i + 1, j) * u) * (1. - w) + (q(i, j + 1) * (1. - u) + q(i + 1, j + 1) * u) * w);
            } }
        }
        let m = v.iter().sum::<f32>() / v.len() as f32; let d = (v.iter().map(|x| (x - m).powi(2)).sum::<f32>() / v.len() as f32).sqrt();
        for (i, x) in v.iter().enumerate() { out[i * 4 + c as usize] = ((0.5 + (x - m) / d * 0.115).clamp(0., 1.) * 255.) as u8; }
    }
    out
}

impl App {
    fn build(mut g: Gpu, mats: Vec<f32>, ncol: u32, nnor: u32, tiles: Vec<u32>) -> App {
        let dev = g.dev.clone();
        let u = BufferUsages::STORAGE;
        let chunks = sbuf(&dev, "куски", SLOTS as u64 * 32, u);
        let mbuf = sbuf(&dev, "материалы", mats.len() as u64 * 4, u);
        g.q.write_buffer(&mbuf, 0, bytemuck::cast_slice(&mats));
        let status = sbuf(&dev, "обмер", 16384 * 4, u);
        let frame = sbuf(&dev, "кадр", size_of::<Frame>() as u64, BufferUsages::UNIFORM);
        let tu = TextureUsages::TEXTURE_BINDING | TextureUsages::COPY_DST | TextureUsages::RENDER_ATTACHMENT;
        let col = tex(&dev, "цвета", TEX, TEX, ncol, 11, 1, TextureFormat::Rgba8UnormSrgb, tu);
        let nor = tex(&dev, "рельеф", NOR, NOR, nnor.max(1), 10, 1, TextureFormat::Rgba8Unorm, tu);
        let top = tex(&dev, "сверху", 3456, 3200, 1, 12, 1, TextureFormat::Rgba8UnormSrgb, tu);
        let nt = tex(&dev, "шум", 256, 256, 1, 9, 1, TextureFormat::Rgba8Unorm, tu);
        g.q.write_texture(nt.as_image_copy(), &noise(), TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(1024), rows_per_image: None }, Extent3d { width: 256, height: 256, depth_or_array_layers: 1 });
        let mut enc = dev.create_command_encoder(&Default::default());
        g.mips(&mut enc, &nt, 0);
        g.q.submit([enc.finish()]);
        use TextureViewDimension::*;
        let l0 = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: Some("общее"), entries: &[uni(0), sto(1), sto(2), t2(3, D2Array, true), t2(4, D2Array, true), t2(5, D2, true), sampler(6, false), sto(7), t2(8, D2, true), t2(9, D2, false), sampler(10, false)] });
        let l1 = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: Some("тени"), entries: &[depth_tex(0), sampler(1, true)] });
        let ls = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: Some("солнце"), entries: &[buf(0, ShaderStages::VERTEX, BufferBindingType::Uniform, true)] });
        let lt = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: Some("деревья"), entries: &[sto(0), buf(1, ShaderStages::VERTEX, BufferBindingType::Storage { read_only: true }, true), uni(2)] });
        let li = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: Some("атлас"), entries: &[t2(0, D2, true), t2(1, D2, true)] });
        let lb = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: Some("снимок"), entries: &[buf(0, ShaderStages::VERTEX, BufferBindingType::Uniform, true)] });
        let c = ShaderStages::COMPUTE;
        let lc = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: Some("отбор"), entries: &[buf(0, c, BufferBindingType::Uniform, false), buf(1, c, BufferBindingType::Storage { read_only: true }, false), buf(2, c, BufferBindingType::Storage { read_only: false }, false), buf(3, c, BufferBindingType::Storage { read_only: false }, false)] });
        let sm = |n: &str, s: String| dev.create_shader_module(ShaderModuleDescriptor { label: Some(n), source: ShaderSource::Wgsl(s.into()) });
        let common = wgsl("common.wgsl", include_str!("shaders/common.wgsl"));
        let mesh = sm("поверхности", format!("{common}\n{}", wgsl("mesh.wgsl", include_str!("shaders/mesh.wgsl"))));
        let scene = sm("небо и даль", format!("{common}\n{}", wgsl("scene.wgsl", include_str!("shaders/scene.wgsl"))));
        let trees = sm("деревья", format!("{common}\n{}", wgsl("trees.wgsl", include_str!("shaders/trees.wgsl"))));
        let tsh = sm("тени деревьев", format!("{common}\n{}\n{}", wgsl("trees.wgsl", include_str!("shaders/trees.wgsl")), wgsl("trees_shadow.wgsl", include_str!("shaders/trees_shadow.wgsl"))));
        let main = [Some(&l0), Some(&l1)];
        let tg = [Some(ColorTargetState { format: g.cfg.format, blend: None, write_mask: ColorWrites::ALL })];
        let no = DepthBiasState::default();
        let draw = |label, m, vs, fs, mesh, cover, cmp, write, groups: &[Option<&BindGroupLayout>], consts: &[(&str, f64)]| Pipe { label, m, vs, fs: Some(fs), groups, mesh, targets: &tg, samples: SAMPLES, cover, depth: Some((cmp, write, no)), consts }.build(&dev);
        let gr = CompareFunction::GreaterEqual;
        let sb = DepthBiasState { constant: 2, slope_scale: 1.6, clamp: 0. };
        let cast = |label, m, vs, fs, mesh, groups: &[Option<&BindGroupLayout>]| Pipe { label, m, vs, fs, groups, mesh, targets: &[], samples: 1, cover: false, depth: Some((CompareFunction::Less, true, sb)), consts: &[] }.build(&dev);
        let tr = [Some(&l0), Some(&l1), Some(&lt), Some(&li)];
        let bt = [Some(TextureFormat::Rgba8UnormSrgb.into()), Some(TextureFormat::Rgba8Unorm.into())];
        let p = Pipes {
            solid: draw("дома", &mesh, "vs", "solid", true, false, gr, true, &main, &[]), alpha: draw("заборы", &mesh, "vs", "alpha", true, true, gr, true, &main, &[]),
            ground: draw("земля", &mesh, "vs", "ground", true, false, gr, true, &main, &[]), road: draw("дороги", &mesh, "vs", "road", true, false, gr, true, &main, &[]), water: draw("вода", &mesh, "vs", "water", true, false, gr, true, &main, &[]),
            sky: draw("небо", &scene, "sky_vs", "sky_fs", false, false, gr, false, &main, &[]),
            land: [32., 8.].map(|n| draw("даль", &scene, "land_vs", "land_fs", false, false, gr, true, &main, &[("N", n)])),
            sh_solid: cast("тень домов", &mesh, "sh_vs", None, true, &[Some(&l0), None, Some(&ls)]), sh_alpha: cast("тень заборов", &mesh, "sh_vs", Some("sh_fs"), true, &[Some(&l0), None, Some(&ls)]),
            tree: draw("деревья", &trees, "vs", "fs", true, true, gr, true, &tr[..3], &[]), imp: draw("дальние деревья", &trees, "imp_vs", "imp_fs", false, true, gr, true, &tr, &[]),
            sh_tree: cast("тень деревьев", &tsh, "sh_vs", Some("sh_fs"), true, &[Some(&l0), Some(&ls), Some(&lt)]), sh_imp: cast("тень дальних", &tsh, "sh_imp_vs", Some("sh_imp_fs"), false, &[Some(&l0), Some(&ls), Some(&lt), Some(&li)]),
            bake: Pipe { label: "снимок дерева", m: &trees, vs: "bake_vs", fs: Some("bake_fs"), groups: &[Some(&l0), None, None, Some(&lb)], mesh: true, targets: &bt, samples: 1, cover: false, depth: Some((CompareFunction::Greater, true, no)), consts: &[] }.build(&dev),
        };
        let samp = dev.create_sampler(&SamplerDescriptor { address_mode_u: AddressMode::Repeat, address_mode_v: AddressMode::Repeat, mag_filter: FilterMode::Linear, min_filter: FilterMode::Linear, mipmap_filter: MipmapFilterMode::Linear, anisotropy_clamp: 8, ..Default::default() });
        let clamp = dev.create_sampler(&SamplerDescriptor { mag_filter: FilterMode::Linear, min_filter: FilterMode::Linear, mipmap_filter: MipmapFilterMode::Linear, ..Default::default() });
        let cmp = dev.create_sampler(&SamplerDescriptor { mag_filter: FilterMode::Linear, min_filter: FilterMode::Linear, compare: Some(CompareFunction::LessEqual), ..Default::default() });
        let st = tex(&dev, "карты теней", 2048, 2048, 3, 1, 1, DEPTH, TextureUsages::RENDER_ATTACHMENT | TextureUsages::TEXTURE_BINDING);
        let sh_views = (0..3).map(|i| st.create_view(&TextureViewDescriptor { dimension: Some(D2), base_array_layer: i, array_layer_count: Some(1), ..Default::default() })).collect();
        let main_bg = bind(&dev, &l1, &[BindingResource::TextureView(&view(&st, D2Array)), BindingResource::Sampler(&cmp)]);
        let sun_buf = sbuf(&dev, "солнце", 768, BufferUsages::UNIFORM);
        let sun_bg = bind(&dev, &ls, &[BindingResource::Buffer(BufferBinding { buffer: &sun_buf, offset: 0, size: BufferSize::new(64) })]);
        let mut city = City::new(&dev, &g.q, chunks.clone());
        city.list(&tiles);
        let nv = view(&nt, D2);
        let samps = (samp, clamp);
        let blank = tex(&dev, "пусто", 1, 1, 1, 1, 1, TextureFormat::R32Float, tu & !TextureUsages::RENDER_ATTACHMENT);
        let bg = common_bg(&dev, &l0, &frame, &chunks, &mbuf, &col, &nor, &nv, &samps, &status, &top, &view(&blank, D2));
        App { cam: Camera::new(), city, p, lay: Lay { tree: lt, imp: li, shot: lb, comp: lc }, frame, mats: mbuf, status, col, nor, top, bg, main_bg, sun_buf, sun_bg, sh_views, cas: [Cascade { c: DVec3::ZERO, stamp: 0 }; 3], forest: None, hour: 11., time: 0., mode: 0., sel: 0, imaged: 0, stat: [0.; 6], trees_k: 1., layouts: l0, noise: nv, hgt: None, samps, g }
    }
}

#[wasm_bindgen]
impl App {
    /// mats: таблица материалов по 12 чисел, tiles: вид, столбец, строка.
    #[cfg(target_arch = "wasm32")]
    pub async fn create(canvas: web_sys::HtmlCanvasElement, mats: Vec<f32>, ncol: u32, nnor: u32, tiles: Vec<u32>) -> Result<App, JsValue> {
        console_error_panic_hook::set_once();
        Ok(App::build(Gpu::new(canvas).await?, mats, ncol, nnor, tiles))
    }
    pub fn resize(&mut self, w: u32, h: u32) { self.g.resize(w, h); }
    /// Картинка: 0 цвет, 1 рельеф, 2 вид сверху.
    #[cfg(target_arch = "wasm32")]
    pub fn image(&mut self, kind: u32, layer: u32, b: web_sys::ImageBitmap) { let t = match kind { 0 => &self.col, 1 => &self.nor, _ => &self.top }.clone(); self.g.image(&t, layer, b); self.imaged += 1; }

    pub fn height(&mut self, lo: f32, sc: f32, w: u32, h: u32, b: &[u8]) {
        self.city.set_coarse(lo, sc, w as usize, h as usize, b);
        let Some((w, h, v)) = self.city.coarse_f32() else { return };
        let t = tex(&self.g.dev, "высоты", w, h, 1, 1, 1, TextureFormat::R32Float, TextureUsages::TEXTURE_BINDING | TextureUsages::COPY_DST);
        self.g.q.write_texture(t.as_image_copy(), bytemuck::cast_slice(&v), TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(w * 4), rows_per_image: None }, Extent3d { width: w, height: h, depth_or_array_layers: 1 });
        self.hgt = Some(view(&t, TextureViewDimension::D2));
        self.bg = common_bg(&self.g.dev, &self.layouts, &self.frame, self.city.chunk_buffer(), &self.mats, &self.col, &self.nor, &self.noise, &self.samps, &self.status, &self.top, self.hgt.as_ref().unwrap());
    }
    pub fn far(&mut self, b: &[u8]) -> Result<(), JsValue> { let m = self.city.parse(&self.g.dev, &self.g.q, b, None)?; self.city.far = Some(m); Ok(()) }
    pub fn houses(&mut self, h: &[f32], poly: &[f32], status: &[u32]) { self.city.set_houses(h, poly); let mut v = vec![0u32]; v.extend_from_slice(status); v.truncate(16384); self.g.q.write_buffer(&self.status, 0, bytemuck::cast_slice(&v)); }
    pub fn tile(&mut self, key: u32, b: &[u8]) -> Result<(), JsValue> { Ok(self.city.loaded(&self.g.dev, &self.g.q, key, b)?) }
    pub fn renew(&mut self, kind: u32, i: u32, j: u32) { self.city.renew(kind, i, j); }
    pub fn wanted(&mut self, limit: usize) -> Vec<u32> { self.city.wanted(self.cam.pos, limit) }

    /// Деревья: образцы и места. Вызывать, когда картинки уже загружены: с них снимается атлас.
    pub fn trees(&mut self, meshes: &[u8], points: &[u8]) -> Result<(), JsValue> {
        let mesh = self.city.parse(&self.g.dev, &self.g.q, meshes, None)?;
        let (dev, q) = (self.g.dev.clone(), self.g.q.clone());
        let n = points.len() as u32 / 16;
        let pts = sbuf(&dev, "места деревьев", points.len() as u64, BufferUsages::STORAGE);
        q.write_buffer(&pts, 0, points);
        // размеры пород по самому подробному образцу
        let v = u16x4(meshes);
        let mut kinds = [Vec4::ZERO; KINDS as usize];
        for k in 0..KINDS as usize {
            let (a, b) = (&mesh.pieces[k * 3], mesh.pieces.get(k * 3 + 1));
            let end = b.map_or(v.len(), |b| b.base as usize);
            let (mut w, mut lo, mut hi) = (0f32, 1f32, 0f32);
            for p in &v[a.base as usize..end] { let q = Vec3::new(p[0] as f32, p[1] as f32, p[2] as f32) * (2. / 65535.) - Vec3::new(1., 1., 0.25); w = w.max(q.x.hypot(q.y)); lo = lo.min(q.z); hi = hi.max(q.z); }
            kinds[k] = vec4(w, lo.max(-0.02), hi, 0.);
        }
        let kb = sbuf(&dev, "породы", KINDS as u64 * 16, BufferUsages::UNIFORM);
        q.write_buffer(&kb, 0, bytemuck::cast_slice(&kinds));
        // атлас: порода по строкам, восемь сторон по столбцам
        let tu = TextureUsages::TEXTURE_BINDING | TextureUsages::RENDER_ATTACHMENT;
        let (ac, an, ad) = (tex(&dev, "атлас цвет", 2048, KINDS * 256, 1, 6, 1, TextureFormat::Rgba8UnormSrgb, tu), tex(&dev, "атлас нормали", 2048, KINDS * 256, 1, 6, 1, TextureFormat::Rgba8Unorm, tu), tex(&dev, "атлас глубина", 2048, KINDS * 256, 1, 1, 1, DEPTH, tu));
        let shot = sbuf(&dev, "снимки", KINDS as u64 * 8 * 256, BufferUsages::UNIFORM);
        for k in 0..KINDS as u64 * 8 { let a = (k % 8) as f32 / 8. * std::f32::consts::TAU; q.write_buffer(&shot, k * 256, bytemuck::cast_slice(&[vec4(a.cos(), a.sin(), 0., 0.), kinds[(k / 8) as usize]])); }
        let sg = bind(&dev, &self.lay.shot, &[BindingResource::Buffer(BufferBinding { buffer: &shot, offset: 0, size: BufferSize::new(32) })]);
        let mut enc = dev.create_command_encoder(&Default::default());
        {
            let one = |t: &Texture| t.create_view(&TextureViewDescriptor { mip_level_count: Some(1), ..Default::default() });
            let (vc, vn, vd) = (one(&ac), one(&an), one(&ad));
            let at = |view, c| Some(RenderPassColorAttachment { view, depth_slice: None, resolve_target: None, ops: Operations { load: LoadOp::Clear(c), store: StoreOp::Store } });
            let mut rp = enc.begin_render_pass(&RenderPassDescriptor { label: Some("атлас"), color_attachments: &[at(&vc, Color::TRANSPARENT), at(&vn, Color { r: 0.5, g: 0.5, b: 1., a: 1. })], depth_stencil_attachment: Some(RenderPassDepthStencilAttachment { view: &vd, depth_ops: Some(Operations { load: LoadOp::Clear(0.), store: StoreOp::Discard }), stencil_ops: None }), ..Default::default() });
            rp.set_pipeline(&self.p.bake); rp.set_bind_group(0, &self.bg, &[]);
            streams(&mut rp, &mesh);
            rp.set_index_buffer(mesh.buf.slice(mesh.off[4]..), IndexFormat::Uint32);
            for k in 0..KINDS * 8 { let m = &mesh.pieces[(k / 8) as usize * 3 + 1]; rp.set_viewport((k % 8) as f32 * 256., (k / 8) as f32 * 256., 256., 256., 0., 1.); rp.set_bind_group(3, &sg, &[k * 256]); rp.draw_indexed(m.first..m.first + m.count, m.base, 0..1); }
        }
        self.g.mips(&mut enc, &ac, 0); self.g.mips(&mut enc, &an, 0);
        q.submit([enc.finish()]);
        let imp_bg = bind(&dev, &self.lay.imp, &[BindingResource::TextureView(&view(&ac, TextureViewDimension::D2)), BindingResource::TextureView(&view(&an, TextureViewDimension::D2))]);
        let size = (IMP + n) as u64 * 4;
        let pick = |l: &str| {
            let cull = sbuf(&dev, l, 144, BufferUsages::UNIFORM);
            let args = sbuf(&dev, l, BUCKETS as u64 * 20, BufferUsages::STORAGE | BufferUsages::INDIRECT);
            let vis = sbuf(&dev, l, size, BufferUsages::STORAGE);
            let comp = bind(&dev, &self.lay.comp, &[cull.as_entire_binding(), pts.as_entire_binding(), args.as_entire_binding(), vis.as_entire_binding()]);
            let draw = bind(&dev, &self.lay.tree, &[pts.as_entire_binding(), BindingResource::Buffer(BufferBinding { buffer: &vis, offset: 0, size: BufferSize::new(n.max(8192) as u64 * 4) }), kb.as_entire_binding()]);
            Pick { cull, args, vis, comp, draw }
        };
        let (main, shade) = (pick("на экран"), pick("в тень"));
        let m = dev.create_shader_module(include_wgsl!("shaders/cull.wgsl"));
        let pl = dev.create_pipeline_layout(&PipelineLayoutDescriptor { label: None, bind_group_layouts: &[Some(&self.lay.comp)], immediate_size: 0 });
        let pipe = dev.create_compute_pipeline(&ComputePipelineDescriptor { label: Some("отбор деревьев"), layout: Some(&pl), module: &m, entry_point: Some("main"), compilation_options: Default::default(), cache: None });
        let mut start = vec![0u32; BUCKETS as usize * 5];
        for b in 0..KINDS as usize * 3 { let m = &mesh.pieces[b]; start[b * 5] = m.count; start[b * 5 + 2] = m.first; start[b * 5 + 3] = m.base as u32; }
        start[KINDS as usize * 15] = 6; // draw_indirect: вершин, экземпляров, первая вершина, первый экземпляр
        self.forest = Some(Forest { mesh, n, start, main, shade, imp_bg, pipe });
        self.city.stamp += 1;
        Ok(())
    }

    pub fn key(&mut self, k: &str, down: bool) {
        let s = &mut self.cam.keys;
        match k { "KeyW" | "ArrowUp" => s.f = down, "KeyS" | "ArrowDown" => s.b = down, "KeyA" | "ArrowLeft" => s.l = down, "KeyD" | "ArrowRight" => s.r = down, "Space" | "KeyE" => s.up = down, "KeyC" | "KeyQ" => s.down = down, "ShiftLeft" | "ShiftRight" => s.run = down, _ => {} }
    }
    pub fn release(&mut self) { self.cam.keys = Default::default(); }
    pub fn look(&mut self, dx: f32, dy: f32) { self.cam.yaw = (self.cam.yaw + dx).rem_euclid(std::f32::consts::TAU); self.cam.pitch = (self.cam.pitch - dy).clamp(-1.55, 1.55); }
    pub fn fly(&mut self, on: bool) { self.cam.fly = on; }
    pub fn speed(&mut self, k: f32) { self.cam.speed = k; }
    pub fn zoom(&mut self, deg: f32) { self.cam.fov = deg.to_radians(); }
    pub fn hour(&mut self, h: f32) { self.hour = h; self.city.stamp += 1; }
    pub fn mode(&mut self, m: f32) { self.mode = m; }
    pub fn select(&mut self, h: u32) { self.sel = h; }
    pub fn quality(&mut self, k: f64) { self.city.range = city::Range { a: 170. * k, b: 1000. * k, m: 300. * k, g: 620. * k }; self.trees_k = k as f32; }
    /// Перенести: x, y, высота глаз (0 значит на землю), азимут и наклон в градусах.
    pub fn place(&mut self, x: f64, y: f64, z: f64, yaw: f32, pitch: f32) { use camera::Solid; let g = self.city.ground(x, y); self.cam.pos = DVec3::new(x, y, if z <= 0. { g + camera::EYE } else { z }); self.cam.yaw = yaw.to_radians(); self.cam.pitch = pitch.to_radians(); }
    /// x, y, z, азимут, наклон, полёт
    pub fn pose(&self) -> Vec<f64> { vec![self.cam.pos.x, self.cam.pos.y, self.cam.pos.z, self.cam.yaw.to_degrees() as f64, self.cam.pitch.to_degrees() as f64, self.cam.fly as i32 as f64] }
    pub fn pick(&self, nx: f32, ny: f32) -> u32 { let a = self.g.cfg.width as f32 / self.g.cfg.height as f32; let t = (self.cam.fov * 0.5).tan(); let f = self.cam.forward(); let r = self.cam.right(); let u = r.cross(f); self.city.pick(self.cam.pos, (f + r * nx * t * a + u * ny * t).normalize(), 400.) }
    /// вызовов, тысяч треугольников, плиток готово, грузится, МБ геометрии, карт теней за кадр
    pub fn stats(&self) -> Vec<f32> { self.stat.to_vec() }

    #[cfg(target_arch = "wasm32")]
    pub fn frame(&mut self, dt: f32) {
        self.time += dt;
        self.cam.step(dt.min(0.1), &self.city);
        let out = match self.g.surf.get_current_texture() { CurrentSurfaceTexture::Success(t) | CurrentSurfaceTexture::Suboptimal(t) => t, CurrentSurfaceTexture::Outdated => { self.g.surf.configure(&self.g.dev, &self.g.cfg); return } _ => return };
        self.draw(&out.texture.create_view(&Default::default()));
        self.g.q.present(out);
    }
}

impl App {
    /// Весь кадр в готовую картинку: одинаково для страницы и для кадров без браузера.
    fn draw(&mut self, v: &TextureView) {
        let (w, h) = (self.g.cfg.width as f32, self.g.cfg.height as f32);
        let (eye, s) = (self.cam.pos, Sun::at(self.hour));
        let vp = self.cam.matrix(w / h);
        let pl = planes(&vp);
        let rd = self.city.ready();
        let stamp = (self.city.stamp as u64) << 8 | 1;
        let (mut calls, mut tris) = (0u32, 0u64);
        let mut enc = self.g.dev.create_command_encoder(&Default::default());

        // карта теней: не больше одной за кадр, ближняя важнее
        let fresh = (0..3).find(|&i| self.cas[i].stamp == 0).or_else(|| (0..3).find(|&i| self.cas[i].stale(i, eye, stamp)));
        if let Some(i) = fresh {
            let c = Cascade::center(i, eye, &s);
            self.cas[i] = Cascade { c, stamp };
            let r = HALF[i];
            self.g.q.write_buffer(&self.sun_buf, i as u64 * 256, bytemuck::cast_slice(&[s.x.extend(0.), s.y.extend(0.), s.dir.extend(0.), c.as_vec3().extend(r)]));
            let off = (c - eye).as_vec3();
            let sp: Vec<Vec4> = [s.x, -s.x, s.y, -s.y].iter().map(|a| a.extend(r - a.dot(off))).collect();
            if let Some(t) = &self.forest { t.cull(&self.g.q, &mut enc, &t.shade, &sp, eye, if i == 0 { [0., 1e9, 1e9] } else if i == 1 { [0., 0., 1e9] } else { [0., 0., 0.] }, 3000.); }
            let mut rp = enc.begin_render_pass(&RenderPassDescriptor { label: Some("тени"), color_attachments: &[], depth_stencil_attachment: Some(RenderPassDepthStencilAttachment { view: &self.sh_views[i], depth_ops: Some(Operations { load: LoadOp::Clear(1.), store: StoreOp::Store }), stencil_ops: None }), ..Default::default() });
            rp.set_bind_group(0, &self.bg, &[]);
            let mut v = vec![];
            self.city.visit(eye, &sp, &rd, 1200., |m, p, d| if p.kind == SOLID || p.kind == ALPHA && i < 2 { v.push((p.kind, m, p, d)) });
            rp.set_bind_group(2, &self.sun_bg, &[i as u32 * 256]);
            batch(&mut rp, &self.city, &mut v, |rp, k| rp.set_pipeline(if k == SOLID { &self.p.sh_solid } else { &self.p.sh_alpha }));
            if let Some(t) = &self.forest { rp.set_bind_group(1, &self.sun_bg, &[i as u32 * 256]); t.draw(&mut rp, &t.shade, &self.p.sh_tree, &self.p.sh_imp); }
        }
        if let Some(t) = &self.forest { let k = self.trees_k; t.cull(&self.g.q, &mut enc, &t.main, &pl, eye, [16. * k, 48. * k, 120. * k], 4200.); }

        let sh = [0, 1, 2].map(|i| { let o = (eye - self.cas[i].c).as_vec3(); vec4(s.x.dot(o), s.y.dot(o), s.dir.dot(o), if self.cas[i].stamp == 0 { 1e-3 } else { HALF[i] }) });
        let fr = Frame { vp, inv: vp.inverse(), eye: eye.as_vec3().extend(self.time), sun: s.dir.extend(1.), sun_c: s.color.extend(0.), sky_c: s.sky.extend(0.), gnd_c: s.ground.extend(0.), hor: s.hor.extend(0.), zen: s.zen.extend(0.), sx: s.x.extend(0.), sy: s.y.extend(0.), sh, opt: vec4(self.mode, self.sel as f32, 0.00021, 1.), scr: vec4(w, h, 0., 0.) };
        self.g.q.write_buffer(&self.frame, 0, bytemuck::bytes_of(&fr));
        {
            let mut rp = enc.begin_render_pass(&RenderPassDescriptor { label: Some("город"), color_attachments: &[Some(RenderPassColorAttachment { view: &self.g.color, depth_slice: None, resolve_target: Some(v), ops: Operations { load: LoadOp::Clear(Color::BLACK), store: StoreOp::Discard } })], depth_stencil_attachment: Some(RenderPassDepthStencilAttachment { view: &self.g.depth, depth_ops: Some(Operations { load: LoadOp::Clear(0.), store: StoreOp::Discard }), stencil_ops: None }), ..Default::default() });
            rp.set_bind_group(0, &self.bg, &[]); rp.set_bind_group(1, &self.main_bg, &[]);
            let mut v = vec![];
            self.city.visit(eye, &pl, &rd, 1e9, |m, p, d| v.push((p.kind, m, p, d)));
            tris += v.iter().map(|q| q.2.count as u64 / 3).sum::<u64>(); calls += v.len() as u32;
            // дома заслоняют остальное, поэтому первыми
            v.iter_mut().for_each(|q| if q.0 == SOLID { q.0 = 0 } else if q.0 <= 1 { q.0 += 1 });
            batch(&mut rp, &self.city, &mut v, |rp, k| rp.set_pipeline(match k { 0 => &self.p.solid, 1 => &self.p.ground, 2 => &self.p.road, WATER => &self.p.water, _ => &self.p.alpha }));
            if self.hgt.is_some() {
                for (k, p) in self.p.land.iter().enumerate() {
                    rp.set_pipeline(p);
                    for j in 0..NY { for i in 0..NX {
                        let c = DVec3::new(city::X0 + (i as f64 + 0.5) * city::T, city::Y0 + (j as f64 + 0.5) * city::T, 75.) - eye;
                        let near = c.truncate().length() < 1400.;
                        let e = DVec3::new(130., 130., 40.);
                        if near != (k == 0) || !self.city.land(i, j, eye) || !camera::seen(&pl, (c - e).as_vec3(), (c + e).as_vec3()) { continue; }
                        let n = if k == 0 { 34 } else { 10 };
                        rp.draw(0..n * n * 6, (j * NX + i) as u32..(j * NX + i) as u32 + 1); calls += 1; tris += (n * n * 2) as u64;
                    } }
                }
            }
            rp.set_pipeline(&self.p.sky); rp.draw(0..3, 0..1);
            if let Some(t) = &self.forest { t.draw(&mut rp, &t.main, &self.p.tree, &self.p.imp); calls += BUCKETS; }
        }
        self.g.q.submit([enc.finish()]);
        let (a, b) = self.city.progress();
        self.stat = [calls as f32, tris as f32 / 1000., a as f32, b as f32, self.city.bytes as f32 / 1e6, fresh.is_some() as i32 as f32];
        let _ = (GROUND, Piece::clone);
    }
}

/// Тот же движок без браузера: кадры для сверки с панорамой, examples/kadr.rs.
#[cfg(not(target_arch = "wasm32"))]
impl App {
    pub async fn headless(w: u32, h: u32, mats: Vec<f32>, ncol: u32, nnor: u32, tiles: Vec<u32>) -> Result<App, String> { Ok(App::build(Gpu::headless(w, h).await?, mats, ncol, nnor, tiles)) }
    pub fn pixels(&mut self, kind: u32, layer: u32, rgba: &[u8]) { let t = match kind { 0 => &self.col, 1 => &self.nor, _ => &self.top }.clone(); self.g.pixels(&t, layer, rgba); self.imaged += 1; }
    pub fn bare(&mut self) { self.forest = None; self.city.stamp += 1; }
    /// завал камеры: куда смотрит её верх
    pub fn lean(&mut self, x: f32, y: f32, z: f32) { self.cam.up = glam::vec3(x, y, z); }
    pub fn ground(&self, x: f64, y: f64) -> f64 { use camera::Solid; self.city.ground(x, y) }
    pub fn loaded(&mut self, key: u32, b: &[u8]) -> Result<(), String> { self.city.loaded(&self.g.dev, &self.g.q, key, b) }
    /// Кадр в память, точки RGBA подряд. Три прохода: за проход рисуется одна карта теней.
    pub fn shot(&mut self) -> Vec<u8> {
        let (w, h) = (self.g.cfg.width, self.g.cfg.height);
        let t = tex(&self.g.dev, "кадр в память", w, h, 1, 1, 1, self.g.cfg.format, TextureUsages::RENDER_ATTACHMENT | TextureUsages::COPY_SRC);
        let v = t.create_view(&Default::default());
        self.draw(&v);
        while self.stat[5] > 0. { self.draw(&v); }
        let row = (w * 4).div_ceil(256) * 256;
        let b = self.g.dev.create_buffer(&BufferDescriptor { label: Some("кадр наружу"), size: (row * h) as u64, usage: BufferUsages::COPY_DST | BufferUsages::MAP_READ, mapped_at_creation: false });
        let mut enc = self.g.dev.create_command_encoder(&Default::default());
        enc.copy_texture_to_buffer(t.as_image_copy(), TexelCopyBufferInfo { buffer: &b, layout: TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: None } }, t.size());
        self.g.q.submit([enc.finish()]);
        b.slice(..).map_async(MapMode::Read, |r| r.expect("кадр не прочитан"));
        self.g.dev.poll(PollType::wait_indefinitely()).expect("видеокарта молчит");
        let m = b.slice(..).get_mapped_range().expect("кадр не отображён");
        m.chunks_exact(row as usize).flat_map(|r| r[..w as usize * 4].to_vec()).collect()
    }
}

fn u16x4(b: &[u8]) -> Vec<[u16; 4]> { let h: Vec<u32> = b[..32].chunks_exact(4).map(|c| u32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect(); let at = 32 + h[2] as usize * 48; b[at..at + h[3] as usize * 8].chunks_exact(8).map(|c| [0, 1, 2, 3].map(|k| u16::from_le_bytes([c[k * 2], c[k * 2 + 1]]))).collect() }

#[allow(clippy::too_many_arguments)]
fn common_bg(dev: &Device, l: &BindGroupLayout, frame: &Buffer, chunks: &Buffer, mats: &Buffer, col: &Texture, nor: &Texture, noise: &TextureView, s: &(Sampler, Sampler), status: &Buffer, top: &Texture, hgt: &TextureView) -> BindGroup {
    use TextureViewDimension::*;
    bind(dev, l, &[frame.as_entire_binding(), chunks.as_entire_binding(), mats.as_entire_binding(), BindingResource::TextureView(&view(col, D2Array)), BindingResource::TextureView(&view(nor, D2Array)), BindingResource::TextureView(noise), BindingResource::Sampler(&s.0), status.as_entire_binding(), BindingResource::TextureView(&view(top, D2)), BindingResource::TextureView(hgt), BindingResource::Sampler(&s.1)])
}

fn streams(rp: &mut RenderPass, m: &Mesh) { for i in 0..4 { rp.set_vertex_buffer(i as u32, m.buf.slice(m.off[i]..m.off[i + 1])); } }

/// Куски по видам и от ближних к дальним. Буферы меняются, только когда меняется плитка.
fn batch<'a>(rp: &mut RenderPass, city: &City, v: &mut [(usize, &'a Mesh, &'a Piece, f32)], set: impl Fn(&mut RenderPass, usize)) {
    v.sort_by(|a, b| a.0.cmp(&b.0).then(a.3.total_cmp(&b.3)));
    let (mut kind, mut mesh, mut quad) = (usize::MAX, std::ptr::null(), 2);
    for (k, m, p, _) in v.iter() {
        if m.off[4] == 0 { continue; }
        if *k != kind { set(rp, *k); kind = *k; }
        if !std::ptr::eq(*m, mesh) { streams(rp, m); mesh = *m; quad = 2; }
        if p.quad as i32 != quad { if p.quad { rp.set_index_buffer(city.quad.slice(..), IndexFormat::Uint32); } else { rp.set_index_buffer(m.buf.slice(m.off[4]..), IndexFormat::Uint32); } quad = p.quad as i32; }
        rp.draw_indexed(p.first..p.first + p.count, p.base, p.slot..p.slot + 1);
    }
}

impl Forest {
    #[allow(clippy::too_many_arguments)]
    fn cull(&self, q: &Queue, enc: &mut CommandEncoder, p: &Pick, pl: &[Vec4], eye: DVec3, lod: [f32; 3], far: f32) {
        let mut c = [0f32; 36];
        for (i, v) in pl.iter().take(6).enumerate() { c[i * 4..i * 4 + 4].copy_from_slice(&v.to_array()); }
        c[24..27].copy_from_slice(&eye.as_vec3().to_array()); c[28..31].copy_from_slice(&lod);
        c[32] = f32::from_bits(self.n); c[34] = f32::from_bits(pl.len().min(6) as u32); c[35] = far;
        q.write_buffer(&p.cull, 0, bytemuck::cast_slice(&c));
        q.write_buffer(&p.args, 0, bytemuck::cast_slice(&self.start));
        let mut cp = enc.begin_compute_pass(&ComputePassDescriptor { label: Some("отбор деревьев"), timestamp_writes: None });
        cp.set_pipeline(&self.pipe); cp.set_bind_group(0, &p.comp, &[]); cp.dispatch_workgroups(self.n.div_ceil(128), 1, 1);
    }
    fn draw(&self, rp: &mut RenderPass, p: &Pick, near: &RenderPipeline, far: &RenderPipeline) {
        rp.set_pipeline(near); streams(rp, &self.mesh); rp.set_index_buffer(self.mesh.buf.slice(self.mesh.off[4]..), IndexFormat::Uint32);
        for k in 0..KINDS { let mut at = k * 10752; for (l, c) in CAP.iter().enumerate() { rp.set_bind_group(2, &p.draw, &[at * 4]); rp.draw_indexed_indirect(&p.args, ((k * 3 + l as u32) * 20) as u64); at += c; } }
        rp.set_pipeline(far); rp.set_bind_group(2, &p.draw, &[IMP * 4]); rp.set_bind_group(3, &self.imp_bg, &[]); rp.draw_indirect(&p.args, KINDS as u64 * 60);
        let _ = &p.vis;
    }
}
