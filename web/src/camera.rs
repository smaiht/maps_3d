//! Камера и ходьба. Мир: X на восток, Y на север, Z вверх, метры от Советского / Красного переулка.
use glam::{DVec3, Mat4, Vec3, Vec4, vec3};

pub const EYE: f64 = 1.68;

pub struct Camera {
    pub pos: DVec3,
    pub yaw: f32,   // азимут в радианах: 0 север, по часовой
    pub pitch: f32,
    pub fov: f32,
    pub fly: bool,
    pub up: Vec3, // завал: у камеры панорамы вертикаль бывает наклонена на 1-2 градуса
    pub speed: f32, // множитель, колёсико
    vel: Vec3,
    fall: f32,
    pub keys: Keys,
}

#[derive(Default, Clone, Copy)]
pub struct Keys { pub f: bool, pub b: bool, pub l: bool, pub r: bool, pub up: bool, pub down: bool, pub run: bool }

/// Что камера спрашивает у города: высота земли и стены домов.
pub trait Solid {
    fn ground(&self, x: f64, y: f64) -> f64;
    fn push(&self, x: f64, y: f64, z: f64, r: f64) -> (f64, f64);
}

impl Camera {
    pub fn new() -> Self {
        Self { pos: DVec3::new(0., -20., 65.), yaw: 0.6, pitch: 0., fov: 62f32.to_radians(), fly: false, up: Vec3::Z, speed: 1., vel: Vec3::ZERO, fall: 0., keys: Keys::default() }
    }
    pub fn forward(&self) -> Vec3 { vec3(self.yaw.sin() * self.pitch.cos(), self.yaw.cos() * self.pitch.cos(), self.pitch.sin()) }
    pub fn right(&self) -> Vec3 { vec3(self.yaw.cos(), -self.yaw.sin(), 0.) }

    pub fn step(&mut self, dt: f32, w: &impl Solid) {
        let k = self.keys;
        let ax = |a: bool, b: bool| a as i32 as f32 - b as i32 as f32;
        let fw = if self.fly { self.forward() } else { vec3(self.yaw.sin(), self.yaw.cos(), 0.) };
        let mut d = fw * ax(k.f, k.b) + self.right() * ax(k.r, k.l);
        if self.fly { d.z += ax(k.up, k.down); }
        let d = d.normalize_or_zero();
        // пешком 1,6 и 4,5 м/с, в полёте 14 и 60
        let v = if self.fly { if k.run { 60. } else { 14. } } else if k.run { 4.5 } else { 1.6 } * self.speed;
        self.vel = self.vel.lerp(d * v, 1. - (-dt * if self.fly { 7. } else { 11. }).exp());
        let mut p = self.pos + (self.vel * dt).as_dvec3();
        if self.fly {
            p.z = p.z.max(w.ground(p.x, p.y) + 0.4);
        } else {
            let (x, y) = w.push(p.x, p.y, self.pos.z - EYE, 0.32);
            let g = w.ground(x, y) + EYE;
            // вниз с обрыва падаем, вверх по склону поднимаемся плавно
            if self.pos.z > g + 0.35 { self.fall += 9.8 * dt; p.z = (self.pos.z - (self.fall * dt) as f64).max(g); }
            else { self.fall = 0.; p.z = self.pos.z + (g - self.pos.z) * (1. - (-dt * 14.).exp()) as f64; }
            p.x = x; p.y = y;
        }
        self.pos = p;
    }

    /// Проекция с камерой в начале координат (точность не зависит от места в городе) и обратной глубиной.
    pub fn matrix(&self, aspect: f32) -> Mat4 {
        Mat4::perspective_infinite_reverse_rh(self.fov, aspect, 0.08) * Mat4::look_to_rh(Vec3::ZERO, self.forward(), self.up)
    }
}

/// Плоскости пирамиды, нормали внутрь. Дальней нет: проекция бесконечная.
pub fn planes(m: &Mat4) -> [Vec4; 5] {
    let r = |i| m.row(i);
    let n = |v: Vec4| v / v.truncate().length();
    [n(r(3) + r(0)), n(r(3) - r(0)), n(r(3) + r(1)), n(r(3) - r(1)), n(r(3) - r(2))]
}

/// Коробка (в координатах камеры) хотя бы частью внутри плоскостей.
pub fn seen(pl: &[Vec4], lo: Vec3, hi: Vec3) -> bool {
    pl.iter().all(|p| {
        let v = vec3(if p.x > 0. { hi.x } else { lo.x }, if p.y > 0. { hi.y } else { lo.y }, if p.z > 0. { hi.z } else { lo.z });
        p.truncate().dot(v) + p.w >= 0.
    })
}
