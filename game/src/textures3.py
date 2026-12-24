"""Недостающие бесшовные текстуры: сруб, профлист, щебёнка, песок, битум. Та же раскладка: *_c.jpg цвет, *_n.jpg R,G наклон, B шероховатость.  python textures3.py OUT"""
import sys
import numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf
OUT = sys.argv[1]; N = 1024


def noise(beta=1.8, lo=1, hi=None, ax=1., ay=1., seed=0):
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(N)[:, None]*N*ay; fx = np.fft.rfftfreq(N)[None]*N*ax; f = np.hypot(fx, fy); f[0, 0] = 1; a = f**(-beta/2)*(f >= lo); a = a*np.exp(-(f/hi)**2) if hi else a; z = np.fft.irfft2(np.fft.rfft2(r.standard_normal((N, N)))*a, s=(N, N)); return (z-z.mean())/z.std()
hexc = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255
mix = lambda a, b, t: a*(1-t[..., None])+b*t[..., None]
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))


def save(name, col, h, rough, metres, k=1.):
    cv2.imwrite(f'{OUT}/{name}_c.jpg', np.clip(col[..., ::-1]*255, 0, 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 86]); px = metres/N; gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*px)*k; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*px)*k; n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); cv2.imwrite(f'{OUT}/{name}_n.jpg', (np.dstack([np.clip(rough, 0, 1), n[..., 1]*.5+.5, n[..., 0]*.5+.5])*255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 90])


y, x = np.mgrid[0:N, 0:N]/N; fine = noise(.6, seed=1); mid = noise(1.6, 4, seed=2)
# сруб: 10 венцов по 0,24 м
v = y*10; row = np.floor(v).astype(int) % 10; f = v-np.floor(v); r = np.random.default_rng(3).normal(size=10)[row]; g = noise(1.3, 8, ax=1, ay=.10, seed=4); prof = np.sqrt(np.clip(1-(2*f-1)**2, 0, 1)); gap = ss(.09, .02, np.minimum(f, 1-f)); ck = ss(1.9, 2.6, noise(1.5, 6, ax=1, ay=.06, seed=5)); b = .86+.05*r+.05*g+.03*mid-.10*(1-prof)-.55*gap-.28*ck; save('logs', np.dstack([b, b*.985, b*.965]), gf(.075*prof+.0012*g-.006*ck, .8, mode='wrap'), .82+0*b, 2.4, .8)
# профлист: 20 рёбер на 2,3 м, листы внахлёст
u = x*20; q = u-np.floor(u); rib = ss(.0, .16, q)*ss(.62, .46, q); st = noise(1.4, 3, ax=8, ay=1, seed=6); lap = ss(.012, .0, np.minimum(x*2 % 1, 1-(x*2 % 1))/2); b = .93+.012*fine+.02*mid+.03*st-.18*lap-.05*(1-rib); save('prof', np.dstack([b, b, b*.995]), gf(.020*rib, 1.2, mode='wrap'), .46+.06*mid, 2.3, .9)
# щебёночная дорога, 3 м
st1 = noise(.35, hi=190, seed=7); st2 = noise(.5, hi=85, lo=6, seed=8); big = noise(2.4, hi=8, seed=9); peb = ss(.9, 2., st2+.5*st1); c = mix(np.broadcast_to(hexc('#8d8372'), (N, N, 3)), hexc('#6f6657'), ss(-1.4, 1.4, st1+.6*mid)); c = mix(c, hexc('#a39c8d'), peb*.75); c = mix(c, hexc('#7a6a52'), ss(.4, 1.8, big)*.5); save('gravel', c, gf(.0045*st1+.007*st2+.006*peb, .7, mode='wrap'), .93-.05*peb, 3., .8)
# песок, 3 м
rp = noise(1.6, 9, ax=1, ay=3.4, hi=60, seed=10); c = mix(np.broadcast_to(hexc('#b9a785'), (N, N, 3)), hexc('#a08f70'), ss(-1.5, 1.5, .5*fine+mid)); c = mix(c, hexc('#7d705a'), ss(1.9, 2.6, st2)*.6); save('sand', c, gf(.004*rp+.0012*fine+.004*mid, .8, mode='wrap'), .95+0*rp, 3., .8)
# битум плоских крыш, 4 м
b = .24+.02*fine+.02*mid+.03*big; sm = ss(.006, .0, np.minimum(x*4 % 1, 1-(x*4 % 1))/4); c = np.dstack([b+.10*sm*0-.06*sm]*3); c = mix(c, hexc('#5d5a52'), ss(.8, 2.2, noise(2, 3, seed=11))*.5); save('bitumen', c, gf(.0012*fine+.002*mid+.004*sm, .8, mode='wrap'), .9+0*b, 4., .8)
