import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..'))
import os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
FD = _ROOT+'/work/fonts/'; TMP = _ROOT+'/work/ttf/'; os.makedirs(TMP, exist_ok=True)
F = {'sans': ('oswald', 500), 'slav': ('ruslan-display', 400), 'script': ('lobster', 400), 'pt': ('pt-sans', 700)}


def font(name, sub, size):
    d, w = F[name]; p = f'{TMP}{d}-{sub}.ttf'
    if not os.path.exists(p): t = TTFont(f'{FD}{d}/files/{d}-{sub}-{w}-normal.woff'); t.flavor = None; t.save(p)
    return ImageFont.truetype(p, size)


def text(d, s, xy, sz, f, col, w=None, anchor='mm', st=0, sc=None):
    """Строка из кириллического и латинского файлов шрифта, вписанная в ширину w."""
    while True:
        fs = [(c, font(f, 'cyrillic' if ord(c) > 1000 else 'latin', sz)) for c in s]; L = sum(q.getlength(c) for c, q in fs)
        if not w or L <= w or sz < 8: break
        sz = int(sz*min(.97, w/L))
    x = xy[0]-L/2
    for c, q in fs: d.text((x, xy[1]), c, font=q, fill=col, anchor='lm', stroke_width=st, stroke_fill=sc); x += q.getlength(c)


def noise_(n, m, beta, ax, ay, seed):
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(m)[:, None]*m*ay; fx = np.fft.rfftfreq(n)[None]*n*ax; f = np.hypot(fx, fy); f[0, 0] = 1
    z = np.fft.irfft2(np.fft.rfft2(r.standard_normal((m, n)))*f**(-beta/2)*(f >= 1), s=(m, n)); return (z-z.mean())/z.std()


def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)


def bleed(im):
    """Цвет под прозрачными пикселями: иначе по краям листьев тёмная кайма."""
    a = np.asarray(im).astype(float); al = a[..., 3:]/255; acc = a[..., :3]*al; w = al.copy(); out = acc.copy(); ow = w.copy()
    for r in (2, 6, 20, 60):
        b = lambda q: cv2.GaussianBlur(q, (0, 0), r).reshape(q.shape); f = 10.**(-r/6.); out += b(acc)*f; ow += b(w)*f
    c = out/np.maximum(ow, 1e-9); return Image.fromarray(np.dstack([np.where(al > .95, a[..., :3], np.clip(c, 0, 255)), a[..., 3:]]).astype('u1'))
