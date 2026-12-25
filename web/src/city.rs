//! Город плитками: что загружено, что видно, где земля и стены.
use crate::camera::{Solid, seen};
use glam::{DVec3, Vec3, Vec4, dvec2, vec3};
use std::collections::HashMap;
use wgpu::*;

pub const NX: i32 = 27;
pub const NY: i32 = 25;
pub const T: f64 = 256.;
pub const X0: f64 = -3584.;
pub const Y0: f64 = -3072.;
pub const SLOTS: u32 = 24576;
pub const GROUND: usize = 0;
pub const SOLID: usize = 2;
pub const ALPHA: usize = 3;
pub const WATER: usize = 4;
const HEAD: usize = 32;

/// Кусок геометрии: одна клетка 64 м одного вида поверхности.
#[derive(Clone)]
pub struct Piece { pub lo: Vec3, pub hi: Vec3, pub kind: usize, pub quad: bool, pub first: u32, pub count: u32, pub base: i32, pub cell: u32, pub slot: u32 }

pub struct Mesh { pub buf: Buffer, pub off: [u64; 5], pub pieces: Vec<Piece>, pub bytes: u64 }
pub struct Heights { lo: f32, sc: f32, v: Vec<u16> }

#[derive(Clone, Copy, PartialEq)]
enum State { Idle, Loading, Ready }
struct Tile { key: u32, x: f64, y: f64, state: State, mesh: Option<Mesh> }
struct House { x: f32, y: f32, z: f32, h: f32, a: u32, n: u32, r: f32 }

/// Дальности в метрах: подробные дома, упрощённые дома, дворы, подробная земля.
#[derive(Clone, Copy)]
pub struct Range { pub a: f64, pub b: f64, pub m: f64, pub g: f64 }

pub struct City {
    tiles: Vec<Tile>,
    pub far: Option<Mesh>,
    hgt: HashMap<(i32, i32), Heights>,
    coarse: Option<(f32, f32, usize, usize, Vec<u16>)>,
    houses: Vec<House>,
    poly: Vec<f32>,
    grid: HashMap<(i32, i32), Vec<u32>>,
    free: Vec<u32>,
    chunks: Buffer,
    pub quad: Buffer,
    pub quads: u32,
    pub range: Range,
    pub bytes: u64,
    pub stamp: u32, // растёт, когда геометрия изменилась: тени пора перерисовать
}

fn u32s(b: &[u8], at: usize, n: usize) -> Vec<u32> { b[at..at + n * 4].chunks_exact(4).map(|c| u32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect() }
fn u16s(b: &[u8]) -> Vec<u16> { b.chunks_exact(2).map(|c| u16::from_le_bytes([c[0], c[1]])).collect() }

pub fn quad_buffer(dev: &Device, q: &Queue, n: u32) -> Buffer {
    let v: Vec<u32> = (0..n).flat_map(|i| [0, 1, 2, 0, 2, 3].map(|k| i * 4 + k)).collect();
    let b = dev.create_buffer(&BufferDescriptor { label: Some("четвёрки"), size: v.len() as u64 * 4, usage: BufferUsages::INDEX | BufferUsages::COPY_DST, mapped_at_creation: false });
    q.write_buffer(&b, 0, bytemuck::cast_slice(&v));
    b
}

impl City {
    pub fn new(dev: &Device, q: &Queue, chunks: Buffer) -> Self {
        Self {
            tiles: vec![], far: None, hgt: HashMap::new(), coarse: None, houses: vec![], poly: vec![], grid: HashMap::new(), free: (0..SLOTS).rev().collect(), chunks,
            quad: quad_buffer(dev, q, 1 << 16), quads: 1 << 16, range: Range { a: 170., b: 1000., m: 300., g: 620. }, bytes: 0, stamp: 0,
        }
    }

    /// Файл плитки: заголовок, таблица кусков, четыре потока вершин, индексы, высоты.
    pub fn parse(&mut self, dev: &Device, q: &Queue, b: &[u8], tile: Option<(i32, i32)>) -> Result<Mesh, String> {
        let h = u32s(b, 0, 8);
        if h[0] != 0x4754_5355 { return Err("не плитка города".into()); }
        let (n, nv, ni, nh) = (h[2] as usize, h[3] as u64, h[4] as u64, h[5] as usize);
        let at = HEAD + n * 48;
        let size = nv * 20 + ni * 4;
        let mut pieces = Vec::with_capacity(n);
        for i in 0..n {
            let w = u32s(b, HEAD + i * 48, 12);
            let f = |k: usize| f32::from_bits(w[k]);
            let lo = vec3(f(0), f(1), f(2));
            let sc = vec3(f(4), f(5), f(6));
            let Some(slot) = self.free.pop() else { return Err("кончились места под куски".into()) };
            q.write_buffer(&self.chunks, slot as u64 * 32, bytemuck::cast_slice(&[w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]]));
            if w[7] == 1 && w[9] / 6 > self.quads { self.quads = (w[9] / 6).next_power_of_two(); self.quad = quad_buffer(dev, q, self.quads); }
            pieces.push(Piece { lo, hi: lo + sc * 65535., kind: w[3] as usize, quad: w[7] == 1, first: w[8], count: w[9], base: w[10] as i32, cell: w[11], slot });
        }
        let buf = dev.create_buffer(&BufferDescriptor { label: Some("плитка"), size: size.max(4), usage: BufferUsages::VERTEX | BufferUsages::INDEX | BufferUsages::COPY_DST, mapped_at_creation: false });
        q.write_buffer(&buf, 0, &b[at..at + size as usize]);
        if let (Some(t), true) = (tile, nh > 0) {
            let a = at + size as usize;
            let f = u32s(b, a, 2);
            let mut v = u16s(&b[a + 8..a + 8 + nh * 2]);
            for r in v.chunks_exact_mut(257) { let mut s = 0u16; for x in r { s = s.wrapping_add(*x); *x = s; } }
            self.hgt.insert(t, Heights { lo: f32::from_bits(f[0]), sc: f32::from_bits(f[1]), v });
        }
        self.bytes += size; self.stamp += 1;
        Ok(Mesh { buf, off: [0, nv * 8, nv * 12, nv * 16, nv * 20], pieces, bytes: size })
    }
    fn drop_mesh(&mut self, m: Mesh) { self.bytes -= m.bytes; self.free.extend(m.pieces.iter().map(|p| p.slot)); m.buf.destroy(); self.stamp += 1; }

    /// Список плиток из указателя: вид, столбец, строка.
    pub fn list(&mut self, v: &[u32]) {
        self.tiles = v.chunks_exact(3).map(|t| Tile { key: t[0] << 16 | t[1] << 8 | t[2], x: X0 + t[1] as f64 * T, y: Y0 + t[2] as f64 * T, state: State::Idle, mesh: None }).collect();
    }
    pub fn chunk_buffer(&self) -> &Buffer { &self.chunks }
    pub fn set_coarse(&mut self, lo: f32, sc: f32, w: usize, h: usize, b: &[u8]) { self.coarse = Some((lo, sc, w, h, u16s(b))); }
    pub fn coarse_f32(&self) -> Option<(u32, u32, Vec<f32>)> { self.coarse.as_ref().map(|(lo, sc, w, h, v)| (*w as u32, *h as u32, v.iter().map(|x| lo + *x as f32 * sc).collect())) }

    /// Дома для столкновений и выбора: x y z высота, начало и число точек контура.
    pub fn set_houses(&mut self, h: &[f32], poly: &[f32]) {
        self.poly = poly.to_vec(); self.houses.clear(); self.grid.clear();
        for (i, v) in h.chunks_exact(6).enumerate() {
            let (a, n) = (v[4] as u32, v[5] as u32);
            let r = (0..n).map(|k| { let j = ((a + k) * 2) as usize; (poly[j] - v[0]).hypot(poly[j + 1] - v[1]) }).fold(0., f32::max);
            for x in ((v[0] - r) / 64.).floor() as i32..=((v[0] + r) / 64.).floor() as i32 { for y in ((v[1] - r) / 64.).floor() as i32..=((v[1] + r) / 64.).floor() as i32 { self.grid.entry((x, y)).or_default().push(i as u32); } }
            self.houses.push(House { x: v[0], y: v[1], z: v[2], h: v[3], a, n, r });
        }
    }

    fn radius(&self, key: u32) -> f64 { match key >> 16 { 0 => self.range.g, 1 => self.range.a, 2 => self.range.b, _ => self.range.m } }
    fn dist(t: &Tile, e: DVec3) -> f64 { let c = |v: f64, a: f64| (a - v).max(v - a - T).max(0.); let up = (e.z - 75.).max(0.); (c(e.x, t.x).powi(2) + c(e.y, t.y).powi(2) + up * up).sqrt() }

    /// Что грузить дальше, от ближнего к дальнему. Ушедшее далеко выгружается.
    pub fn wanted(&mut self, e: DVec3, limit: usize) -> Vec<u32> {
        let mut out: Vec<(f64, usize)> = vec![];
        let mut gone = vec![];
        for (i, t) in self.tiles.iter().enumerate() {
            let (d, r) = (Self::dist(t, e), self.radius(t.key));
            if t.state == State::Idle && d < r + 40. { out.push((d / if t.key >> 16 == 0 { 2. } else { 1. }, i)); }
            if t.state == State::Ready && d > r * 1.25 + 160. { gone.push(i); }
        }
        for i in gone { let k = self.tiles[i].key; if let Some(m) = self.tiles[i].mesh.take() { self.drop_mesh(m); } self.tiles[i].state = State::Idle; if k >> 16 == 0 { self.hgt.remove(&((k >> 8 & 255) as i32, (k & 255) as i32)); } }
        let busy = self.tiles.iter().filter(|t| t.state == State::Loading).count();
        out.sort_by(|a, b| a.0.total_cmp(&b.0));
        out.into_iter().take(limit.saturating_sub(busy)).map(|(_, i)| { self.tiles[i].state = State::Loading; self.tiles[i].key }).collect()
    }
    pub fn loaded(&mut self, dev: &Device, q: &Queue, key: u32, b: &[u8]) -> Result<(), String> {
        let Some(i) = self.tiles.iter().position(|t| t.key == key) else { return Ok(()) };
        if b.is_empty() { self.tiles[i].state = State::Idle; return Ok(()); }
        let t = (key >> 16 == 0).then_some(((key >> 8 & 255) as i32, (key & 255) as i32));
        let m = self.parse(dev, q, b, t)?;
        if let Some(o) = self.tiles[i].mesh.replace(m) { self.drop_mesh(o); }
        self.tiles[i].state = State::Ready;
        Ok(())
    }
    /// Плитка на диске изменилась: загрузить заново, старая рисуется, пока новая не пришла.
    pub fn renew(&mut self, kind: u32, i: u32, j: u32) {
        let key = kind << 16 | i << 8 | j;
        match self.tiles.iter_mut().find(|t| t.key == key) { Some(t) => t.state = State::Idle, None => self.tiles.push(Tile { key, x: X0 + i as f64 * T, y: Y0 + j as f64 * T, state: State::Idle, mesh: None }) }
    }
    pub fn progress(&self) -> (usize, usize) { (self.tiles.iter().filter(|t| t.state == State::Ready).count(), self.tiles.iter().filter(|t| t.state == State::Loading).count()) }
    fn has(&self, key: u32) -> bool { self.tiles.iter().any(|t| t.key == key && t.mesh.is_some()) }

    /// Уровень подробности каждой плитки заранее, чтобы не искать на каждом куске.
    pub fn ready(&self) -> Ready { let mut r = Ready([[false; 3]; (NX * NY) as usize]); for t in &self.tiles { let k = (t.key >> 16) as usize; if k < 3 && t.mesh.is_some() { r.0[((t.key & 255) as i32 * NX + (t.key >> 8 & 255) as i32) as usize][k] = true; } } r }

    /// Обойти видимые куски. at: место камеры, pl: плоскости в её координатах, lim: дальше не нужно (для теней).
    pub fn visit<'a>(&'a self, e: DVec3, pl: &[Vec4], rd: &Ready, lim: f64, mut f: impl FnMut(&'a Mesh, &'a Piece, f32)) {
        let r = self.range;
        let cell = |c: u32| { let (t, q) = ((c >> 4) as i32, (c & 15) as i32); dvec2(X0 + (t % NX) as f64 * T + (q % 4) as f64 * 64. + 32., Y0 + (t / NX) as f64 * T + (q / 4) as f64 * 64. + 32.) };
        // 0 подробно, 1 упрощённо, 2 объёмом; чего ещё нет, заменяет следующий
        let level = |c: u32| {
            let d = ((cell(c) - e.truncate()).length_squared() + (e.z - 75.).max(0.).powi(2)).sqrt();
            let h = rd.0[(c >> 4) as usize];
            if d < r.a && h[1] { 0 } else if d < r.b && h[2] { 1 } else { 2 }
        };
        let mut go = |m: &'a Mesh, lv: Option<u32>, max: f64| {
            for p in &m.pieces {
                if let Some(l) = lv { if p.cell != u32::MAX && level(p.cell) != l { continue; } }
                let (lo, hi) = ((p.lo.as_dvec3() - e).as_vec3(), (p.hi.as_dvec3() - e).as_vec3());
                let d = vec3(0f32.clamp(lo.x.min(hi.x), hi.x), 0f32.clamp(lo.y, hi.y), 0f32.clamp(lo.z, hi.z)).length();
                if d as f64 > max.min(lim) || !seen(pl, lo, hi) { continue; }
                f(m, p, d);
            }
        };
        for t in &self.tiles {
            let Some(m) = &t.mesh else { continue };
            match t.key >> 16 { 0 => go(m, None, r.g + 300.), 1 => go(m, Some(0), 1e9), 2 => go(m, Some(1), 1e9), _ => go(m, None, r.m) }
        }
        if let Some(m) = &self.far { go(m, Some(2), 1e9); }
    }
    pub fn land(&self, i: i32, j: i32, e: DVec3) -> bool { let t = Tile { key: 0, x: X0 + i as f64 * T, y: Y0 + j as f64 * T, state: State::Idle, mesh: None }; let _ = e; !self.has((i as u32) << 8 | j as u32) || Self::dist(&t, e) > self.range.g + 300. }

    fn inside(&self, h: &House, x: f32, y: f32) -> bool {
        let p = |k: u32| { let j = ((h.a + k % h.n) * 2) as usize; (self.poly[j], self.poly[j + 1]) };
        (0..h.n).filter(|&k| { let ((ax, ay), (bx, by)) = (p(k), p(k + 1)); (ay > y) != (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax }).count() % 2 == 1
    }
    /// Какой дом под прицелом: шаг вдоль луча до земли или стены. Номер с единицы, ноль значит никакой.
    pub fn pick(&self, e: DVec3, d: Vec3, max: f32) -> u32 {
        let mut t = 0.3f32;
        while t < max {
            let p = e + (d * t).as_dvec3();
            let near = self.grid.get(&((p.x / 64.).floor() as i32, (p.y / 64.).floor() as i32));
            for &i in near.into_iter().flatten() { let h = &self.houses[i as usize]; let (x, y, z) = (p.x as f32, p.y as f32, p.z as f32); if h.n > 2 && z > h.z - 2. && z < h.z + h.h && (x - h.x).hypot(y - h.y) < h.r + 0.1 && self.inside(h, x, y) { return i + 1; } }
            if p.z < self.ground(p.x, p.y) - 0.3 { return 0; }
            t += (t * 0.01).clamp(0.12, 1.5);
        }
        0
    }
}

pub struct Ready([[bool; 3]; (NX * NY) as usize]);

impl Solid for City {
    fn ground(&self, x: f64, y: f64) -> f64 {
        let (fx, fy) = ((x - X0).clamp(0., NX as f64 * T - 0.01), (y - Y0).clamp(0., NY as f64 * T - 0.01));
        let mix = |a: f64, b: f64, c: f64, d: f64, u: f64, v: f64| (a * (1. - u) + b * u) * (1. - v) + (c * (1. - u) + d * u) * v;
        let t = ((fx / T) as i32, (fy / T) as i32);
        if let Some(h) = self.hgt.get(&t) {
            let (a, b) = (fx - t.0 as f64 * T, fy - t.1 as f64 * T);
            let (i, j) = (a as usize, b as usize);
            let g = |i: usize, j: usize| (h.lo + h.v[j * 257 + i] as f32 * h.sc) as f64;
            return mix(g(i, j), g(i + 1, j), g(i, j + 1), g(i + 1, j + 1), a.fract(), b.fract());
        }
        let Some((lo, sc, w, hh, v)) = &self.coarse else { return 60. };
        let (a, b) = (fx / 4., fy / 4.);
        let (i, j) = ((a as usize).min(w - 2), (b as usize).min(hh - 2));
        let g = |i: usize, j: usize| (lo + v[j * w + i] as f32 * sc) as f64;
        mix(g(i, j), g(i + 1, j), g(i, j + 1), g(i + 1, j + 1), a - i as f64, b - j as f64)
    }
    /// Вытолкнуть человека радиуса r из стен.
    fn push(&self, x: f64, y: f64, z: f64, r: f64) -> (f64, f64) {
        let (mut x, mut y) = (x as f32, y as f32);
        let r = r as f32;
        let Some(near) = self.grid.get(&((x / 64.).floor() as i32, (y / 64.).floor() as i32)) else { return (x as f64, y as f64) };
        for &i in near {
            let h = &self.houses[i as usize];
            if h.n < 3 || (x - h.x).hypot(y - h.y) > h.r + r || z as f32 > h.z + h.h { continue; }
            let inn = self.inside(h, x, y);
            let mut best = (f32::MAX, 0., 0.);
            for k in 0..h.n {
                let j = ((h.a + k) * 2) as usize; let l = ((h.a + (k + 1) % h.n) * 2) as usize;
                let (ax, ay, bx, by) = (self.poly[j], self.poly[j + 1], self.poly[l], self.poly[l + 1]);
                let (dx, dy) = (bx - ax, by - ay);
                let t = (((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy).max(1e-6)).clamp(0., 1.);
                let (qx, qy) = (ax + dx * t, ay + dy * t);
                let d = (x - qx).hypot(y - qy);
                if d < best.0 { best = (d, qx, qy); }
            }
            let (d, qx, qy) = best;
            // внутри дома (появились там) стены не держат: выйти можно
            if !inn && d < r && d > 1e-4 { x = qx + (x - qx) / d * r; y = qy + (y - qy) / d * r; }
        }
        (x as f64, y as f64)
    }
}
