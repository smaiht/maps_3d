#!/usr/bin/env python3
"""Процедурные бесшовные текстуры для отрезка улицы. Ни одного пикселя съёмки: всё из шума и рисования.
Цвет: *_c.jpg (sRGB). Рельеф: *_n.jpg, R и G = наклон, B = шероховатость.   python3 textures.py OUT"""
import os, sys
import numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf, map_coordinates
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); N = 1024
rs = np.random.default_rng(3)


def noise(n=N, beta=1.8, lo=1, hi=None, ax=1.0, ay=1.0, seed=None, m=None):
    """Бесшовный шум со спектром 1/f^beta, нормированный к N(0,1)."""
    r = np.random.default_rng(seed) if seed is not None else rs; m = m or n
    fy = np.fft.fftfreq(m)[:, None]*m*ay; fx = np.fft.rfftfreq(n)[None]*n*ax
    f = np.hypot(fx, fy); f[0, 0] = 1
    a = f**(-beta/2)*(f >= lo)
    if hi: a = a*np.exp(-(f/hi)**2)
    z = np.fft.irfft2(np.fft.rfft2(r.standard_normal((m, n)))*a, s=(m, n))
    return (z-z.mean())/z.std()


def wrap(z, s): return gf(z, s, mode='wrap')
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255
def mix(a, b, t): return a*(1-t[..., None])+b*t[..., None]


def save(name, col, h=None, rough=None, k=1.0, metres=3.0):
    cv2.imwrite(f'{OUT}/{name}_c.jpg', np.clip(col[..., ::-1]*255, 0, 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 84])
    if h is None: return
    px = metres/h.shape[1]                                             # h в метрах
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*px)*k; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*px)*k
    n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    im = np.dstack([np.clip(rough, 0, 1), n[..., 1]*.5+.5, n[..., 0]*.5+.5])     # BGR
    cv2.imwrite(f'{OUT}/{name}_n.jpg', (im*255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 88])


def bricks(nx, ny, gap, soft, jit=.0, seed=1, bond=.5):
    """Маска кладки 0..1 (1 = кирпич), номер кирпича."""
    y, x = np.mgrid[0:N, 0:N]/N
    wx = noise(beta=2.5, seed=seed+50)*jit; wy = noise(beta=2.5, seed=seed+51)*jit
    v = (y+wy)*ny; row = np.floor(v).astype(int); u = (x+wx)*nx+(row % 2)*bond
    cu = u-np.floor(u); cv_ = v-row
    d = np.minimum(np.minimum(cu, 1-cu)/nx, np.minimum(cv_, 1-cv_)/ny)
    return ss(gap/2-soft, gap/2+soft, d), (row % ny)*nx+(np.floor(u).astype(int) % nx)


def lines(count, seed, wid=1, wob=2.2, length=(100, 420), size=N, m=None):
    """Трещины: бесшовные случайные ломаные."""
    r = np.random.default_rng(seed); im = np.zeros((m or size, size), np.uint8); H, W = im.shape
    for _ in range(count):
        p = r.uniform(0, [W, H]); a = r.uniform(0, 6.28); L = r.integers(*length); pts = [p.copy()]
        for _ in range(L//6):
            a += r.normal(0, .28)*wob/2.2; p = p+6*np.array([np.cos(a), np.sin(a)]); pts.append(p.copy())
        P = np.array(pts)
        for ox in (-W, 0, W):
            for oy in (-H, 0, H):
                cv2.polylines(im, [np.int32((P+[ox, oy])*16)], False, 255, wid, cv2.LINE_AA, 4)
    return im/255.


def main():
    y, x = np.mgrid[0:N, 0:N]/N
    fine, mid, big = noise(beta=.6, seed=11), noise(beta=1.6, lo=4, seed=12), noise(beta=2.6, hi=9, seed=13)
    streak = noise(beta=1.5, ax=1, ay=9, lo=5, seed=14)
    # --- крашеная кирпичная кладка (дом 101/103): цвет множителем, сам цвет задаёт материал. 3 м
    b, idx = bricks(11, 40, .0045, .0024, .0009)
    r = np.random.default_rng(5).normal(size=11*40)[idx]
    chip = ss(2.35, 2.9, noise(beta=1.35, lo=6, seed=21))
    v = .93+.012*fine+.014*mid+.02*big+.016*streak+.012*r-.035*(1-b)
    c = np.dstack([v, v*.995, v*.985]); c = mix(c, np.array([.63, .55, .5]), chip*.6)
    h = .0032*b+.0007*r*b+.0006*fine+.0014*mid-.002*chip
    save('paint', c, wrap(h, .8), .82+.03*mid+.06*chip, .8)
    # --- штукатурка (74, 70). 3 м
    cr = wrap(lines(7, 31, 1, 2.6, (80, 260)), .6)
    v = .93+.012*fine+.018*mid+.028*big+.022*streak
    c = np.dstack([v, v*.996, v*.985]); c = mix(c, np.array([.5, .46, .42]), np.clip(cr*.75, 0, 1)); c = mix(c, np.array([.7, .66, .6]), chip*.5)
    save('plaster', c, wrap(.0011*fine+.0035*mid+.003*big, .8)-.0016*cr-.002*chip, .86+.03*mid, .8)
    # --- побелка, облезшая до кирпича (72). 4 м
    b, idx = bricks(15, 54, .0034, .0015, .0011, seed=4)
    r = np.random.default_rng(6).normal(size=15*54)[idx]
    red = mix(np.broadcast_to(hexc('#9a5a45'), (N, N, 3)), hexc('#7c4636'), ss(-1, 1.6, r+.5*mid)); red = mix(red, hexc('#b9a898'), 1-b); red = red*(1+.06*fine[..., None])
    pz = noise(beta=2.1, lo=2, seed=23)+.45*r+.35*noise(beta=1, seed=24); peel = ss(1.55, 1.9, pz)
    halo = ss(.9, 1.55, pz)
    v = .915+.014*fine+.02*mid+.025*big+.02*streak-.03*(1-b)
    c = np.dstack([v, v*.993, v*.97]); c = mix(c, np.array([.80, .74, .66]), halo*.55); c = mix(c, red*1.05, peel)
    save('peel', c, wrap(.004*b+.0009*r*b+.0007*fine+.0012*mid, .7)-.0035*peel*(.5+.5*b), .85+.05*peel, .75, 4.0)
    # --- голый кирпич. 3 м
    b, idx = bricks(12, 40, .005, .0016, .0006, seed=8); r = np.random.default_rng(7).normal(size=480)[idx]
    c = mix(np.broadcast_to(hexc('#a4604a'), (N, N, 3)), hexc('#7d4536'), ss(-1.2, 1.5, r+.5*mid)); c = mix(c, hexc('#b3a596'), 1-b)*(1+.05*fine[..., None])
    save('brick', c, wrap(.006*b+.001*r*b+.0008*fine, .6), .88+.02*mid, .8)
    # --- фальцевая кровля: 8 картин по 0,6 м на 4,8 м; v вдоль ската
    for nm, base, rust in (('metal', '#b4bdc2', .0), ('metalrust', '#a9b0b2', 1.0)):
        cu = np.floor(x*8).astype(int); off = np.random.default_rng(9).uniform(size=8)[cu]; vv = (y*3+off) % 3; cv_ = np.floor(vv).astype(int)
        r = np.random.default_rng(10).normal(size=24)[cv_*8+cu]; jo = np.minimum(vv % 1, 1-(vv % 1))
        c = hexc(base)*(1+.045*r+.012*fine+.03*mid+.02*streak)[..., None]
        c = mix(c, hexc('#8b8f90'), ss(.012, .004, jo)*.7)
        ru = ss(1.0, 1.9, noise(beta=1.9, lo=3, seed=41)+.6*r+.5*ss(.12, .0, jo))*rust
        c = mix(c, mix(np.broadcast_to(hexc('#a5673c'), (N, N, 3)), hexc('#7b4a2e'), ss(-1, 1, mid)), ru*.9)
        c = mix(c, hexc('#7f8689'), ss(1.1, 2.4, noise(beta=2, ay=3, lo=3, seed=42))*.35)
        save(nm, c, wrap(.004*noise(beta=3, hi=14, seed=43)+.0012*mid, 1.5)+.003*ss(.012, .004, jo), np.clip(.42+.05*mid+.4*ru, 0, 1), 1.0, 4.8)
    # --- красная крашеная кровля
    c = hexc('#8d3f34')*(1+.03*fine+.06*mid+.07*big+.05*streak)[..., None]; c = mix(c, hexc('#5e3a33'), ss(1.3, 2.2, noise(beta=1.9, lo=3, seed=44))*.6)
    save('metalred', c, wrap(.004*noise(beta=3, hi=14, seed=43)+.0012*mid, 1.5), .55+.06*mid, 1.0, 4.8)
    # --- асфальт, 2,5 м
    st = noise(beta=.15, hi=300, seed=51); st2 = noise(beta=.4, hi=130, seed=52)
    g = .505+.026*st+.024*st2+.016*mid+.012*big; ag = ss(1.6, 2.4, st2+.4*st); g = g+.09*ag
    c = np.dstack([g*1.045, g, g*.94])
    save('asphalt', c, wrap(.0014*st+.0022*st2, .6), .9-.05*ag, .75, 2.5)
    # --- брусчатка, 2 м: 10 x 20 плиток
    b, idx = bricks(10, 20, .0042, .0016, .0011, seed=12); r = np.random.default_rng(13).normal(size=200)[idx]
    g = .56+.045*r+.028*st+.02*mid; c = np.dstack([g*1.05, g*1.0, g*.93]); c = mix(c, np.array([.36, .345, .30]), (1-b)*.85); c = mix(c, hexc('#6c6b52'), (1-b)*ss(.4, 1.6, big)*.6)
    save('pavers', c, wrap(.0055*b+.0012*r*b+.0007*st, .7), .87+.02*mid, .8, 2.0)
    # --- доска крашеная, 16 досок на 2,4 м
    v = y*16; row = np.floor(v).astype(int); f = v-row; r = np.random.default_rng(15).normal(size=16)[row % 16]
    grain = noise(beta=1.3, ax=10, ay=1, lo=8, seed=61); gap = ss(.055, .015, np.minimum(f, 1-f))
    v = .93+.02*r+.022*grain+.012*mid+.02*big-.42*gap; c = np.dstack([v, v*.99, v*.98]); c = mix(c, np.array([.55, .45, .4]), ss(2.1, 2.9, grain+.4*mid)*.6)
    save('boards', c, wrap(.007*(1-gap)+.0009*grain, .8), .7+.04*mid, .7, 2.4)
    # --- трава, 2 м
    g1 = noise(beta=.7, seed=71); g2 = noise(beta=1.8, lo=3, seed=72)
    c = mix(np.broadcast_to(hexc('#65773a'), (N, N, 3)), hexc('#87905a'), ss(-1.4, 1.6, g1+.5*g2)); c = mix(c, hexc('#3c5123'), ss(.6, 2, noise(beta=.8, seed=73))*.7); c = mix(c, hexc('#8b7d55'), ss(1.6, 2.4, g2)*.5)
    save('grass', c, wrap(.012*g1, .9), .95+0*g1, .8, 2.0)
    # --- бетон, 2 м
    pit = ss(2.1, 2.8, noise(beta=.6, hi=160, seed=81)); v = .60+.012*fine+.03*mid+.03*big+.02*streak-.12*pit
    save('concrete', np.dstack([v*1.01, v, v*.965]), wrap(.0012*fine+.002*mid, .7)-.002*pit, .9+.02*mid, .8, 2.0)
    # --- дерево дверей
    gr = noise(beta=1.5, ax=1, ay=11, lo=6, seed=91); c = hexc('#8f4f24')*(1+.12*gr+.03*fine)[..., None]
    save('wood', c, wrap(.0008*gr, .6), .5+.05*gr, .7, 1.5)
    # --- земля клумб
    c = hexc('#4d4033')*(1+.2*g1+.15*mid)[..., None]; save('soil', c, wrap(.01*g1, .9), .96+0*g1, .8, 1.5)
    # --- проезжая часть целиком, 2048 x 256 на 160 x 20 м: латки, трещины, пятна. Множитель к асфальту
    W, H = 2048, 256; R = np.random.default_rng(101); m = 1+.03*noise(W, 2.2, seed=102, m=H)+.02*noise(W, 1.2, seed=103, m=H)
    c = np.dstack([m*1.0, m*1.0, m*1.0]).astype(np.float32)
    for _ in range(9):                                                 # заплаты
        a, w, l = R.uniform(0, W), R.uniform(14, 60), R.uniform(20, 90); q = np.array([[a, 0], [a+l, 0], [a+l, w], [a, w]])+[0, R.uniform(60, 180)]
        k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [np.int32(q+R.normal(0, 3, (4, 2)))], 255); k = gf(k/255., 1.0); c = c*(1-k[..., None]*.0)+k[..., None]*R.uniform(-.07, .05)
    oil = ss(1.7, 2.7, noise(W, 1.9, lo=6, seed=108, m=H)); c = c*(1-.16*oil[..., None])
    dust = np.zeros((H, W)); yy = np.abs(np.arange(H)/H*20-10)[:, None]; dust = ss(2.6, 4.2, yy+.3*noise(W, 1.8, lo=8, seed=109, m=H))
    c = c*(1+dust[..., None]*np.array([.16, .13, .07]))
    trk = np.exp(-((yy-1.75)/.55)**2); c = c*(1-.07*trk[..., None]*(1+.3*noise(W, 1.6, ax=.2, seed=110, m=H))[..., None])
    save('road', c*.72)
    # --- сетка трещин, 11 м
    ck = np.clip(wrap(lines(9, 105, 1, 1.3, (260, 1300)), .45)*1.3+wrap(lines(16, 106, 1, 2.2, (40, 220)), .4)*.9+wrap(lines(3, 107, 2, 1.1, (200, 900)), .6)*.7, 0, 1); save('cracks', np.repeat((1-ck)[..., None], 3, 2))
    # --- кора и шум для стёкол/неба не нужны: деревья берут текстуры ez-tree (MIT)


main()
