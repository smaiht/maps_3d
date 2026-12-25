//! Солнце по часам для Великого Устюга в августе и три карты теней вокруг камеры.
use glam::{DVec3, Vec3, vec3};

pub const HALF: [f32; 3] = [30., 115., 430.];

pub struct Sun { pub dir: Vec3, pub color: Vec3, pub sky: Vec3, pub ground: Vec3, pub hor: Vec3, pub zen: Vec3, pub x: Vec3, pub y: Vec3 }

impl Sun {
    pub fn at(hour: f32) -> Self {
        let (lat, dec) = (60.76f32.to_radians(), 14f32.to_radians());
        let t = ((hour - 12.4) * 15.).to_radians();
        let el = (lat.sin() * dec.sin() + lat.cos() * dec.cos() * t.cos()).asin();
        let az = (-t.sin() * dec.cos()).atan2(dec.sin() * lat.cos() - dec.cos() * lat.sin() * t.cos());
        let el = el.max(0.035);
        let dir = vec3(az.sin() * el.cos(), az.cos() * el.cos(), el.sin());
        let k = ((el.to_degrees() - 1.) / 26.).clamp(0., 1.).powf(0.6);
        let color = vec3(1., 0.55, 0.28).lerp(vec3(1., 0.90, 0.76), k) * (0.6 + 4.2 * k);
        let zen = vec3(0.10, 0.13, 0.24).lerp(vec3(0.13, 0.30, 0.72), k) * 1.05;
        let hor = vec3(0.75, 0.45, 0.32).lerp(vec3(0.62, 0.78, 1.0), k) * (0.55 + 0.45 * k);
        let sky = zen.lerp(hor, 0.45) * 1.35;
        let ground = (color * dir.z * 0.16 + sky * 0.35) * vec3(0.75, 0.72, 0.60) * 0.7;
        let x = dir.cross(Vec3::Z).normalize();
        Self { dir, color, sky, ground, hor, zen, x, y: x.cross(dir).normalize() * 1. }
    }
}

/// Карта теней: рисуется заново, только если камера ушла, солнце сдвинулось или изменился город.
#[derive(Clone, Copy)]
pub struct Cascade { pub c: DVec3, pub stamp: u64 }
impl Cascade {
    pub fn stale(&self, i: usize, eye: DVec3, stamp: u64) -> bool { self.stamp != stamp || (self.c - eye).length() > HALF[i] as f64 * 0.22 }
    /// Центр по сетке карты: края теней не дрожат.
    pub fn center(i: usize, eye: DVec3, s: &Sun) -> DVec3 {
        let t = HALF[i] as f64 * 2. / 2048. * 16.;
        let (x, y) = (s.x.as_dvec3(), s.y.as_dvec3());
        let snap = |a: DVec3| { let v = eye.dot(a); (v / t).round() * t - v };
        eye + x * snap(x) + y * snap(y)
    }
}
