// Страница: качает файлы, рисует кнопки, передаёт клавиши. Город и кадр считает Rust (pkg/).
import init, { App } from './pkg/ustyug_web.js';
const $ = id => document.getElementById(id), D = 'data/', KIND = { g: 0, a: 1, b: 2, m: 3 }, LON = 46.3034, LAT = 60.7603, KX = 54514.63, KY = 111425.064;
const fail = t => { $('load').hidden = false; $('load').style.display = ''; $('msg').textContent = t; $('bar').hidden = true; };
let app, idx, houses = [], lock = false, flying = false, painted = false;

// Файл сам по себе (на своём компьютере) или кусок пачки (страница по ссылке, tools/web_pack.py). Пачки держим в памяти, пока их не больше 24
const bags = new Map(), load = async (f, o) => { const r = await fetch(D + f, o); if (!r.ok) throw Error(`${f}: ${r.status}`); return r.arrayBuffer(); };
const ungz = async b => new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
const raw = async f => {
  const p = idx?.pack?.[f]; if (!p) return new Uint8Array(await load(f)); let b = bags.get(p[0]); bags.delete(p[0]);
  b ??= load(p[0], { cache: 'no-cache' }).then(async z => idx.zip ? (await ungz(z)).buffer : z); bags.set(p[0], b); b.catch(() => bags.delete(p[0])); if (bags.size > 24) bags.delete(bags.keys().next().value); return new Uint8Array(await b, p[1], p[2]);
};
const get = async f => ungz(await raw(f));
const tiles = t => Object.keys(t).map(n => [KIND[n[0]], ...n.slice(1).split('_').map(Number)]);
const name = k => 'gabm'[k >> 16] + (k >> 8 & 255) + '_' + (k & 255);

async function start() {
  if (!navigator.gpu) return fail('Нужен браузер с WebGPU: свежий Chrome, Edge или Safari 26.');
  const [i] = await Promise.all([fetch(D + 'index.json', { cache: 'no-cache' }).then(r => r.json()), init()]);
  idx = i; $('made').textContent = `Сборка ${i.made}${i.last ? ', последняя улица: ' + i.last : ''}`; const cv = $('c'); size(cv);
  app = await App.create(cv, new Float32Array(idx.mats.flat()), idx.col.length, idx.nor.length, new Uint32Array(tiles(idx.tiles).flat()));
  let done = 0; const all = idx.col.length + idx.nor.length + 6, step = t => { $('bar').value = ++done / all; if (t) $('msg').textContent = t; };
  const pic = async (kind, layer, f, w, h) => { const b = await createImageBitmap(new Blob([await raw(f)]), { resizeWidth: w, resizeHeight: h, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); app.image(kind, layer, b); b.close(); step(); };
  const [lo, sc, w, h] = idx.hq;
  await Promise.all([...idx.col.map((f, n) => pic(0, n, f, 1024, 1024)), ...idx.nor.map((f, n) => pic(1, n, f, 512, 512)), pic(2, 0, idx.top, 3456, 3200),
    get(idx.height.f).then(b => { app.height(lo, sc, w, h, b); step(); }), get(idx.far.f).then(b => { app.far(b); step(); }), get(idx.houses.f).then(b => { people(JSON.parse(new TextDecoder().decode(b))); step('Сажаю деревья'); })]);
  const [tm, tp] = await Promise.all([get(idx.trees.f), get(idx.points.f)]); app.trees(tm, tp); step();
  from(location.hash) || from('46.306815,60.758454,135,2');
  $('load').style.display = 'none'; keys(cv); requestAnimationFrame(loop); watch();
}

function people(v) {                                                   // [номер OSM, x, y, z, высота, этажей, состояние, адрес, название, контур]
  houses = v; const h = [], p = [];
  for (const q of v) { h.push(q[1], q[2], q[3], q[4], p.length / 2, q[9].length / 2); for (const a of q[9]) p.push(a); }
  app.houses(new Float32Array(h), new Float32Array(p), new Uint32Array(v.map(q => q[6])));
}

// ------------------------------------------------------------------ кадр
let last = 0, acc = 0, n = 0, cpu = 0, inflight = 0;
function size(c) { const k = Math.min(devicePixelRatio, 2) * $('res').value / (devicePixelRatio > 1.4 ? 1.35 : 1); c.width = Math.max(1, Math.round(innerWidth * k)); c.height = Math.max(1, Math.round(innerHeight * k)); app?.resize(c.width, c.height); }
function loop(t) {
  const dt = Math.min((t - last) / 1000, .25); last = t; const a = performance.now(); app.frame(dt); cpu += performance.now() - a; acc += dt; n++;
  if (n % 6 === 0) for (const k of app.wanted(8)) { const f = idx.tiles[name(k)]; inflight++; get(f.f).then(b => app.tile(k, b), () => app.tile(k, new Uint8Array())).finally(() => inflight--); }
  if (acc > .5) {
    const s = app.stats(), p = app.pose(), lat = LAT + p[1] / KY, lon = LON + p[0] / KX;
    $('stat').textContent = `${Math.round(n / acc)} кадров/с, процессор ${(cpu / n).toFixed(1)} мс\n${Math.round(s[1]).toLocaleString('ru')} тыс. треугольников, ${s[0]} вызовов\nплиток ${s[2]}${s[3] ? ', грузится ' + s[3] : ''}, ${Math.round(s[4])} МБ\n${p[0].toFixed(0)}, ${p[1].toFixed(0)}, азимут ${p[3].toFixed(0)}`;
    $('ya').href = `https://yandex.ru/maps/10854/velikiy-ustug/?l=stv%2Csta&ll=${lon.toFixed(6)}%2C${lat.toFixed(6)}&panorama%5Bdirection%5D=${p[3].toFixed(1)}%2C${p[4].toFixed(1)}&panorama%5Bfull%5D=true&panorama%5Bpoint%5D=${lon.toFixed(6)}%2C${lat.toFixed(6)}&panorama%5Bspan%5D=117.2%2C60&z=17`;
    try { history.replaceState(null, '', '#' + [p[0].toFixed(1), p[1].toFixed(1), flying ? p[2].toFixed(1) : 0, p[3].toFixed(1), p[4].toFixed(1)].join(',')); } catch { } acc = n = cpu = 0;
  }
  requestAnimationFrame(loop);
}
// Точка: x,y[,высота,азимут,наклон] в метрах или точка панорамы «долгота,широта,азимут,наклон» как в файлах обмера
function from(h) {
  const v = decodeURIComponent(h.replace(/^#/, '')).split(',').map(Number); if (v.length < 2 || v.some(Number.isNaN)) return false;
  if (Math.abs(v[0] - LON) < .2 && Math.abs(v[1] - LAT) < .1) { mode(false); app.place((v[0] - LON) * KX, (v[1] - LAT) * KY, 0, v[2] || 0, v[3] || 0); return true; }
  mode(v[2] > 0); app.place(v[0], v[1], v[2] || 0, v[3] || 0, v[4] || 0); return true;
}
function mode(f) { flying = f; app.fly(f); $('fly').setAttribute('aria-pressed', f); }

// ------------------------------------------------------------------ дома: карточка и поиск
const STATE = ['не осмотрен', 'осмотрен, окна условные', 'обмерен по панораме'];
function card(i) {
  app.select(i); const c = $('card'); if (!i) return c.hidden = true; const h = houses[i - 1]; c.hidden = false; c.replaceChildren();
  const add = (t, s, cl) => { const e = document.createElement(t); e.textContent = s; if (cl) e.className = cl; c.append(e); return e; };
  add('h2', h[7] || h[8] || 'Без адреса'); if (h[7] && h[8]) add('p', h[8]); add('p', STATE[h[6]], 's' + h[6]); add('p', `${h[5] ? h[5] + ' эт., ' : ''}высота ${h[4]} м`);
  if (h[0] > 0) { const a = add('p', '').appendChild(document.createElement('a')); a.href = 'https://www.openstreetmap.org/way/' + h[0]; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'OSM ' + h[0]; } else add('p', 'номер ' + h[0] + ', на карте нет');
}
function goto(i) {                                                     // встать перед домом со стороны улицы: дальше всего от середины контура
  const h = houses[i], r = Math.max(8, ...Array.from({ length: h[9].length / 2 }, (_, k) => Math.hypot(h[9][k * 2] - h[1], h[9][k * 2 + 1] - h[2]))) + 11;
  mode(true); app.place(h[1] + r * .72, h[2] - r * .72, h[3] + 5.5, 315, -8); card(i + 1);
}
const norm = s => s.toLowerCase().replace(/ё/g, 'е').replace(/улица|переулок|проспект|площадь|[.,]/g, ' ').replace(/\s+/g, ' ').trim();
$('q').oninput = () => {
  const l = $('list'), q = norm($('q').value); l.replaceChildren(); if (q.length < 2) return l.hidden = true;
  const w = q.split(' '), f = houses.map((h, i) => [h, i, norm(h[7] + ' ' + h[8]) + ' ' + h[0]]).filter(x => w.every(k => (' ' + x[2]).includes(' ' + k))).sort((a, b) => a[2].length - b[2].length || a[2].localeCompare(b[2], 'ru', { numeric: true })).slice(0, 12);
  for (const [h, i] of f) { const b = document.createElement('button'); b.type = 'button'; b.className = 's' + h[6]; b.textContent = h[7] || h[8]; b.onclick = () => { goto(i); l.hidden = true; $('c').focus(); }; const e = document.createElement('li'); e.append(b); l.append(e); }
  l.hidden = !f.length;
};
$('find').onsubmit = e => { e.preventDefault(); if (from($('q').value)) return $('c').focus(); $('list').querySelector('button')?.click(); };

// ------------------------------------------------------------------ управление
function keys(c) {
  const typing = e => e.target.matches?.('input[type=search]');
  addEventListener('keydown', e => { if (typing(e) || e.metaKey || e.ctrlKey) return; if (e.code === 'KeyF' && !e.repeat) mode(!flying); if (e.code === 'Digit1' && !e.repeat) $('paint').click(); app.key(e.code, true); if (/^(Arrow|Space)/.test(e.code)) e.preventDefault(); });
  addEventListener('keyup', e => app.key(e.code, false)); addEventListener('blur', () => app.release()); addEventListener('resize', () => size(c));
  let fov = 62, down = null;
  c.onpointerdown = e => { c.focus(); $('list').hidden = true; down = [e.clientX, e.clientY]; if (e.pointerType !== 'mouse') c.setPointerCapture(e.pointerId); };
  c.onpointerup = e => { if (!down) return; const far = Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 4; down = null; if (far) return; if (lock) card(app.pick(0, 0)); else { card(app.pick(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2)); if (e.pointerType === 'mouse') Promise.resolve(c.requestPointerLock?.()).catch(() => { }); } };
  addEventListener('pointermove', e => { const k = .0022 * fov / 62; if (lock) app.look(e.movementX * k, e.movementY * k); else if (down && e.buttons) app.look(-e.movementX * k * 1.4, -e.movementY * k * 1.4); });
  document.addEventListener('pointerlockchange', () => { lock = document.pointerLockElement === c; document.body.classList.toggle('lock', lock); });
  c.addEventListener('wheel', e => { e.preventDefault(); fov = Math.min(80, Math.max(12, fov * Math.exp(e.deltaY * .0012))); app.zoom(fov); }, { passive: false });
  setTimeout(() => $('help').hidden = true, 12000);
  $('fly').onclick = () => mode(!flying); $('paint').onclick = () => { painted = !painted; app.mode(+painted); $('paint').setAttribute('aria-pressed', painted); };
  $('hour').oninput = e => app.hour(+e.target.value); $('far').oninput = e => app.quality(+e.target.value); $('res').oninput = () => size(c); addEventListener('hashchange', () => from(location.hash));
}

// На своём компьютере страница сама замечает новую выгрузку (./u web УЛИЦА) и меняет только изменившиеся плитки
function watch() {
  if (!/^(localhost|127\.)/.test(location.hostname)) return;
  setInterval(async () => {
    const j = await fetch(D + 'index.json', { cache: 'no-cache' }).then(r => r.json()).catch(() => null); if (!j || j.made === idx.made) return; const old = idx; idx = j;
    for (const [n, t] of Object.entries(j.tiles)) if (old.tiles[n]?.f !== t.f) app.renew(...tiles({ [n]: 1 })[0]);
    if (old.houses.f !== j.houses.f) people(JSON.parse(new TextDecoder().decode(await get(j.houses.f))));
  }, 3000);
}
window.ustyug = { get app() { return app; }, go: s => from(String(s)), house: goto };
start().catch(e => { console.error(e); fail(String(e?.message || e)); });
