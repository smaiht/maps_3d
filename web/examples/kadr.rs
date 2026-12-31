//! Кадры настоящей веб-версии без браузера: те же плитки out/web/data, те же шейдеры, свет и деревья, картинка в файл.
//! kadr ДАННЫЕ ПАПКА ШИРИНА ВЫСОТА "имя:долгота,широта,азимут,наклон,угол[,высота глаз]" ...
//! Угол по горизонтали, как у панорамы (98.2); высота глаз от земли, у машины Яндекса около 2,5 м.
use serde_json::Value;
use std::{fs, io::Read, time::Instant};
use ustyug_web::App;

const LON: f64 = 46.3034;
const LAT: f64 = 60.7603;
const KX: f64 = 54514.63;
const KY: f64 = 111425.064;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (data, out, w, h) = (&a[0], &a[1], a[2].parse::<u32>().unwrap(), a[3].parse::<u32>().unwrap());
    let t0 = Instant::now();
    let idx: Value = serde_json::from_slice(&fs::read(format!("{data}/index.json")).unwrap()).unwrap();
    let raw = |f: &str| fs::read(format!("{data}/{f}")).unwrap();
    let get = |f: &str| { let mut v = vec![]; flate2::read::GzDecoder::new(&raw(f)[..]).read_to_end(&mut v).unwrap(); v };
    let s = |v: &Value| v.as_str().unwrap().to_string();
    let mats: Vec<f32> = idx["mats"].as_array().unwrap().iter().flat_map(|r| r.as_array().unwrap().iter().map(|x| x.as_f64().unwrap() as f32)).collect();
    let col: Vec<String> = idx["col"].as_array().unwrap().iter().map(s).collect();
    let nor: Vec<String> = idx["nor"].as_array().unwrap().iter().map(s).collect();
    let mut tiles = vec![];
    for n in idx["tiles"].as_object().unwrap().keys() {
        let (i, j) = n[1..].split_once('_').unwrap();
        tiles.extend(["g", "a", "b", "m"].iter().position(|k| *k == &n[..1]).map(|k| [k as u32, i.parse().unwrap(), j.parse().unwrap()]).unwrap());
    }
    let mut app = pollster::block_on(App::headless(w, h, mats, col.len() as u32, nor.len() as u32, tiles)).unwrap();
    let mut pic = |kind: u32, layer: usize, f: &str, w: u32, h: u32| {
        let m = image::load_from_memory(&raw(f)).unwrap().to_rgba8();
        let m = if m.dimensions() == (w, h) { m } else { image::imageops::resize(&m, w, h, image::imageops::FilterType::CatmullRom) };
        app.pixels(kind, layer as u32, &m);
    };
    for (n, f) in col.iter().enumerate() { pic(0, n, f, 1024, 1024); }
    for (n, f) in nor.iter().enumerate() { pic(1, n, f, 512, 512); }
    pic(2, 0, &s(&idx["top"]), 3456, 3200);
    let hq = |k: usize| idx["hq"][k].as_f64().unwrap();
    app.height(hq(0) as f32, hq(1) as f32, hq(2) as u32, hq(3) as u32, &get(&s(&idx["height"]["f"])));
    app.far(&get(&s(&idx["far"]["f"]))).unwrap();
    let (mut hs, mut poly, mut st) = (vec![], vec![], vec![]);
    for q in serde_json::from_slice::<Vec<Value>>(&get(&s(&idx["houses"]["f"]))).unwrap() {
        let p: Vec<f32> = q[9].as_array().unwrap().iter().map(|x| x.as_f64().unwrap() as f32).collect();
        for k in 1..5 { hs.push(q[k].as_f64().unwrap_or(0.) as f32); }
        hs.push(poly.len() as f32 / 2.); hs.push(p.len() as f32 / 2.); poly.extend(p); st.push(q[6].as_u64().unwrap_or(0) as u32);
    }
    app.houses(&hs, &poly, &st);
    app.trees(&get(&s(&idx["trees"]["f"])), &get(&s(&idx["points"]["f"]))).unwrap();
    println!("{:.1} загружено", t0.elapsed().as_secs_f32());
    if let Ok(v) = std::env::var("HOUR") { app.hour(v.parse().unwrap()); }
    if std::env::var("BEZ").is_ok_and(|v| v == "деревья") { app.bare(); }
    fs::create_dir_all(out).unwrap();
    for v in &a[4..] {
        let (name, p) = v.split_once(':').unwrap();
        let p: Vec<f64> = p.split(',').map(|x| x.trim().parse().unwrap()).collect();
        let (x, y) = if (p[0] - LON).abs() < 0.2 && (p[1] - LAT).abs() < 0.1 { ((p[0] - LON) * KX, (p[1] - LAT) * KY) } else { (p[0], p[1]) };
        let fov = p.get(4).copied().unwrap_or(98.2);
        app.fly(true);
        app.zoom((2. * ((fov.to_radians() / 2.).tan() * h as f64 / w as f64).atan()).to_degrees() as f32);
        app.place(x, y, 100., p[2] as f32, p[3] as f32);
        loop {
            let k = app.wanted(64);
            if k.is_empty() { break; }
            for k in k { let n = format!("{}{}_{}", ["g", "a", "b", "m"][(k >> 16) as usize], k >> 8 & 255, k & 255); app.loaded(k, &get(&s(&idx["tiles"][&n]["f"]))).unwrap(); }
        }
        let g = app.ground(x, y);
        if p.len() > 8 { app.lean(p[6] as f32, p[7] as f32, p[8] as f32); app.place(x, y, p[5], p[2] as f32, p[3] as f32); } // место решено pan.py: высота над морем и завал
        else { app.lean(0., 0., 1.); app.place(x, y, g + p.get(5).copied().unwrap_or(2.5), p[2] as f32, p[3] as f32); }
        let im = app.shot();
        let rgb: Vec<u8> = im.chunks_exact(4).flat_map(|c| [c[0], c[1], c[2]]).collect();
        let f = format!("{out}/{name}.jpg");
        image::codecs::jpeg::JpegEncoder::new_with_quality(fs::File::create(&f).unwrap(), 90).encode(&rgb, w, h, image::ExtendedColorType::Rgb8).unwrap();
        println!("{:.1} {f} земля {g:.2}", t0.elapsed().as_secs_f32());
    }
}
