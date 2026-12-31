//! Устройство, текстуры и сборка конвейеров.
use wgpu::*;

pub const DEPTH: TextureFormat = TextureFormat::Depth32Float;
pub const SAMPLES: u32 = 4;
pub const TEX: u32 = 1024;
pub const NOR: u32 = 512;

pub struct Gpu {
    pub dev: Device,
    pub q: Queue,
    #[cfg(target_arch = "wasm32")]
    pub surf: Surface<'static>,
    pub cfg: SurfaceConfiguration,
    pub color: TextureView,
    pub depth: TextureView,
    mip: Option<(BindGroupLayout, ShaderModule, Sampler)>,
}

pub fn tex(dev: &Device, label: &str, w: u32, h: u32, layers: u32, mips: u32, samples: u32, format: TextureFormat, usage: TextureUsages) -> Texture {
    dev.create_texture(&TextureDescriptor {
        label: Some(label), size: Extent3d { width: w, height: h, depth_or_array_layers: layers }, mip_level_count: mips, sample_count: samples,
        dimension: TextureDimension::D2, format, usage, view_formats: &[], texture_binding_view_dimension: None,
    })
}
pub fn view(t: &Texture, dim: TextureViewDimension) -> TextureView { t.create_view(&TextureViewDescriptor { dimension: Some(dim), ..Default::default() }) }

impl Gpu {
    #[cfg(target_arch = "wasm32")]
    pub async fn new(canvas: web_sys::HtmlCanvasElement) -> Result<Self, String> {
        let (w, h) = (canvas.width().max(1), canvas.height().max(1));
        let mut d = InstanceDescriptor::new_without_display_handle();
        d.backends = Backends::BROWSER_WEBGPU;
        let inst = Instance::new(d);
        let surf = inst.create_surface(SurfaceTarget::Canvas(canvas)).map_err(|e| format!("холст: {e}"))?;
        let ad = inst.request_adapter(&RequestAdapterOptions { power_preference: PowerPreference::HighPerformance, compatible_surface: Some(&surf), ..Default::default() })
            .await.map_err(|e| format!("видеокарта: {e}"))?;
        let al = ad.limits();
        let mut lim = Limits::default();
        lim.max_buffer_size = al.max_buffer_size.min(1 << 30);
        lim.max_storage_buffer_binding_size = al.max_storage_buffer_binding_size.min(1 << 30);
        let (dev, q) = ad.request_device(&DeviceDescriptor { label: Some("Устюг"), required_limits: lim, ..Default::default() }).await.map_err(|e| format!("устройство: {e}"))?;
        let caps = surf.get_capabilities(&ad);
        let format = caps.formats.iter().copied().find(|f| matches!(f, TextureFormat::Bgra8Unorm | TextureFormat::Rgba8Unorm)).unwrap_or(caps.formats[0]);
        let mut cfg = surf.get_default_config(&ad, w, h).ok_or("холст не поддержан")?;
        cfg.format = format;
        cfg.alpha_mode = CompositeAlphaMode::Opaque;
        surf.configure(&dev, &cfg);
        let (color, depth) = targets(&dev, &cfg);
        Ok(Self { dev, q, surf, cfg, color, depth, mip: None })
    }
    /// Без окна и браузера: тот же движок рисует кадр в память (examples/kadr.rs).
    #[cfg(not(target_arch = "wasm32"))]
    pub async fn headless(w: u32, h: u32) -> Result<Self, String> {
        let mut d = InstanceDescriptor::new_without_display_handle();
        d.backends = Backends::VULKAN;
        let ad = Instance::new(d).request_adapter(&RequestAdapterOptions { power_preference: PowerPreference::HighPerformance, ..Default::default() }).await.map_err(|e| format!("видеокарта: {e}"))?;
        let al = ad.limits();
        let mut lim = Limits::default();
        lim.max_buffer_size = al.max_buffer_size.min(1 << 30);
        lim.max_storage_buffer_binding_size = al.max_storage_buffer_binding_size.min(1 << 30);
        let (dev, q) = ad.request_device(&DeviceDescriptor { label: Some("Устюг"), required_limits: lim, ..Default::default() }).await.map_err(|e| format!("устройство: {e}"))?;
        let cfg = SurfaceConfiguration { usage: TextureUsages::RENDER_ATTACHMENT, format: TextureFormat::Rgba8Unorm, width: w, height: h, present_mode: PresentMode::Fifo, desired_maximum_frame_latency: 2, alpha_mode: CompositeAlphaMode::Opaque, view_formats: vec![], color_space: Default::default() };
        let (color, depth) = targets(&dev, &cfg);
        Ok(Self { dev, q, cfg, color, depth, mip: None })
    }
    pub fn resize(&mut self, w: u32, h: u32) {
        if w == 0 || h == 0 || (w == self.cfg.width && h == self.cfg.height) { return; }
        self.cfg.width = w; self.cfg.height = h;
        #[cfg(target_arch = "wasm32")]
        self.surf.configure(&self.dev, &self.cfg);
        (self.color, self.depth) = targets(&self.dev, &self.cfg);
    }

    /// Уменьшенные копии слоя: каждая рисуется из предыдущей.
    pub fn mips(&mut self, enc: &mut CommandEncoder, t: &Texture, layer: u32) {
        let dev = &self.dev;
        let (bl, sm, sa) = self.mip.get_or_insert_with(|| {
            let bl = dev.create_bind_group_layout(&BindGroupLayoutDescriptor { label: None, entries: &[t2(0, TextureViewDimension::D2, true), sampler(1, false)] });
            (bl, dev.create_shader_module(include_wgsl!("shaders/mip.wgsl")), dev.create_sampler(&SamplerDescriptor { mag_filter: FilterMode::Linear, min_filter: FilterMode::Linear, ..Default::default() }))
        });
        let pl = dev.create_pipeline_layout(&PipelineLayoutDescriptor { label: None, bind_group_layouts: &[Some(bl)], immediate_size: 0 });
        let p = dev.create_render_pipeline(&RenderPipelineDescriptor {
            label: Some("уменьшение"), layout: Some(&pl), vertex: VertexState { module: sm, entry_point: Some("vs"), compilation_options: Default::default(), buffers: &[] },
            primitive: Default::default(), depth_stencil: None, multisample: Default::default(),
            fragment: Some(FragmentState { module: sm, entry_point: Some("fs"), compilation_options: Default::default(), targets: &[Some(t.format().into())] }), multiview_mask: None, cache: None,
        });
        for m in 1..t.mip_level_count() {
            let v = |m| t.create_view(&TextureViewDescriptor { dimension: Some(TextureViewDimension::D2), base_mip_level: m, mip_level_count: Some(1), base_array_layer: layer, array_layer_count: Some(1), ..Default::default() });
            let bg = dev.create_bind_group(&BindGroupDescriptor { label: None, layout: bl, entries: &[BindGroupEntry { binding: 0, resource: BindingResource::TextureView(&v(m - 1)) }, BindGroupEntry { binding: 1, resource: BindingResource::Sampler(sa) }] });
            let mut rp = enc.begin_render_pass(&RenderPassDescriptor { color_attachments: &[Some(RenderPassColorAttachment { view: &v(m), depth_slice: None, resolve_target: None, ops: Operations { load: LoadOp::Clear(Color::TRANSPARENT), store: StoreOp::Store } })], ..Default::default() });
            rp.set_pipeline(&p); rp.set_bind_group(0, &bg, &[]); rp.draw(0..3, 0..1);
        }
    }

    /// Готовые точки RGBA в слой массива: то же, что `image`, но без браузера.
    #[cfg(not(target_arch = "wasm32"))]
    pub fn pixels(&mut self, t: &Texture, layer: u32, rgba: &[u8]) {
        self.q.write_texture(TexelCopyTextureInfo { texture: t, mip_level: 0, origin: Origin3d { x: 0, y: 0, z: layer }, aspect: TextureAspect::All }, rgba,
            TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(t.width() * 4), rows_per_image: None }, Extent3d { width: t.width(), height: t.height(), depth_or_array_layers: 1 });
        let mut enc = self.dev.create_command_encoder(&Default::default());
        self.mips(&mut enc, t, layer);
        self.q.submit([enc.finish()]);
    }

    /// Картинка браузера в слой массива, вместе с уменьшенными копиями.
    #[cfg(target_arch = "wasm32")]
    pub fn image(&mut self, t: &Texture, layer: u32, b: web_sys::ImageBitmap) {
        let size = Extent3d { width: t.width(), height: t.height(), depth_or_array_layers: 1 };
        self.q.copy_external_image_to_texture(
            &CopyExternalImageSourceInfo { source: ExternalImageSource::ImageBitmap(b), origin: Origin2d::ZERO, flip_y: false },
            CopyExternalImageDestInfo { texture: t, mip_level: 0, origin: Origin3d { x: 0, y: 0, z: layer }, aspect: TextureAspect::All, color_space: PredefinedColorSpace::Srgb, premultiplied_alpha: false }, size);
        let mut enc = self.dev.create_command_encoder(&Default::default());
        self.mips(&mut enc, t, layer);
        self.q.submit([enc.finish()]);
    }
}

fn targets(dev: &Device, c: &SurfaceConfiguration) -> (TextureView, TextureView) {
    let u = TextureUsages::RENDER_ATTACHMENT;
    (tex(dev, "цвет", c.width, c.height, 1, 1, SAMPLES, c.format, u).create_view(&Default::default()), tex(dev, "глубина", c.width, c.height, 1, 1, SAMPLES, DEPTH, u).create_view(&Default::default()))
}

// ------------------------------------------------------------------ описания привязок
const VF: ShaderStages = ShaderStages::VERTEX_FRAGMENT;
fn e(binding: u32, visibility: ShaderStages, ty: BindingType) -> BindGroupLayoutEntry { BindGroupLayoutEntry { binding, visibility, ty, count: None } }
pub fn buf(binding: u32, st: ShaderStages, ty: BufferBindingType, dynamic: bool) -> BindGroupLayoutEntry { e(binding, st, BindingType::Buffer { ty, has_dynamic_offset: dynamic, min_binding_size: None }) }
pub fn uni(b: u32) -> BindGroupLayoutEntry { buf(b, VF, BufferBindingType::Uniform, false) }
pub fn sto(b: u32) -> BindGroupLayoutEntry { buf(b, VF, BufferBindingType::Storage { read_only: true }, false) }
pub fn t2(b: u32, dim: TextureViewDimension, filterable: bool) -> BindGroupLayoutEntry { e(b, VF, BindingType::Texture { sample_type: TextureSampleType::Float { filterable }, view_dimension: dim, multisampled: false }) }
pub fn depth_tex(b: u32) -> BindGroupLayoutEntry { e(b, VF, BindingType::Texture { sample_type: TextureSampleType::Depth, view_dimension: TextureViewDimension::D2Array, multisampled: false }) }
pub fn sampler(b: u32, cmp: bool) -> BindGroupLayoutEntry { e(b, VF, BindingType::Sampler(if cmp { SamplerBindingType::Comparison } else { SamplerBindingType::Filtering })) }

/// Потоки вершин: место и материал, нормаль и номер дома, развёртка, цвет.
pub const STREAMS: [Option<VertexBufferLayout<'static>>; 4] = {
    const fn s(stride: u64, a: &'static [VertexAttribute]) -> Option<VertexBufferLayout<'static>> { Some(VertexBufferLayout { array_stride: stride, step_mode: VertexStepMode::Vertex, attributes: a }) }
    [s(8, &vertex_attr_array![0 => Uint16x4]), s(4, &vertex_attr_array![1 => Uint32]), s(4, &vertex_attr_array![2 => Float16x2]), s(4, &vertex_attr_array![3 => Unorm8x4])]
};

pub struct Pipe<'a> {
    pub label: &'a str, pub m: &'a ShaderModule, pub vs: &'a str, pub fs: Option<&'a str>, pub groups: &'a [Option<&'a BindGroupLayout>],
    pub mesh: bool, pub targets: &'a [Option<ColorTargetState>], pub samples: u32, pub cover: bool, pub depth: Option<(CompareFunction, bool, DepthBiasState)>, pub consts: &'a [(&'a str, f64)],
}
impl Pipe<'_> {
    pub fn build(self, dev: &Device) -> RenderPipeline {
        let l = dev.create_pipeline_layout(&PipelineLayoutDescriptor { label: Some(self.label), bind_group_layouts: self.groups, immediate_size: 0 });
        let o = PipelineCompilationOptions { constants: self.consts, ..Default::default() };
        dev.create_render_pipeline(&RenderPipelineDescriptor {
            label: Some(self.label), layout: Some(&l), vertex: VertexState { module: self.m, entry_point: Some(self.vs), compilation_options: o, buffers: if self.mesh { &STREAMS } else { &[] } },
            primitive: PrimitiveState::default(),
            depth_stencil: self.depth.map(|(c, w, b)| DepthStencilState { format: DEPTH, depth_write_enabled: Some(w), depth_compare: Some(c), stencil: Default::default(), bias: b }),
            multisample: MultisampleState { count: self.samples, mask: !0, alpha_to_coverage_enabled: self.cover },
            fragment: self.fs.map(|n| FragmentState { module: self.m, entry_point: Some(n), compilation_options: Default::default(), targets: self.targets }), multiview_mask: None, cache: None,
        })
    }
}
