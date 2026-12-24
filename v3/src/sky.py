#!/usr/bin/env python3
"""Небо с кучевыми облаками: луч сквозь слой 3D-шума. Своё, без фотографий.  python3 sky.py OUT.jpg OUT.npy
Равнопромежуточная развёртка: столбец 0 = азимут 0 (север), дальше по часовой; строка 0 = зенит."""
import sys, math
import numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import map_coordinates, gaussian_filter
W, H = 2048, 1024; SCALE = 1.7
SUN_AZ, SUN_EL = 237., 47.
az, el = map(math.radians, (SUN_AZ, SUN_EL)); S = np.array([math.cos(el)*math.sin(az), math.cos(el)*math.cos(az), math.sin(el)])
B0, B1 = 1.05, 2.5                                                            # слой облаков, км


def vol(n, beta, seed, lo=1):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n)*n; fz = np.fft.rfftfreq(n)*n
    k = np.sqrt(f[:, None, None]**2+f[None, :, None]**2+fz[None, None]**2); k[0, 0, 0] = 1
    z = np.fft.irfftn(np.fft.rfftn(r.standard_normal((n, n, n)))*k**(-beta/2)*(k >= lo), s=(n, n, n), axes=(0, 1, 2)); return ((z-z.mean())/z.std()).astype('f4')


V1 = vol(96, 3.6, 5); V2 = vol(96, 2.9, 9, 3); CV = None


def dens(p):
    q1 = map_coordinates(V1, (p/9.5*96).reshape(-1, 3).T, order=1, mode='grid-wrap').reshape(p.shape[:-1])
    h = (p[..., 2]-B0)/(B1-B0); out = np.zeros(h.shape, 'f4'); base = q1-1.62-1.3*np.clip(h-.25, 0, 1)**1.3-3*np.clip(.06-h, 0, 1)/.06*.3
    m = (base > -1.0) & (h > 0) & (h < 1)
    if m.any():
        pp = p[m]; q2 = map_coordinates(V2, (pp/2.6*96).T, order=1, mode='grid-wrap'); q3 = map_coordinates(V2, (pp/.61*96+31).T, order=1, mode='grid-wrap')
        out[m] = np.clip((base[m]+.33*q2+.05*q3)*1.15, 0, 1)
    return out


def clear(d):
    """Безоблачное небо: простая градиентная модель с ореолом."""
    z = np.clip(d[..., 2], 0.0, 1); mu = d @ S; c = np.empty(d.shape, 'f4')
    zen, hor = np.array([.15, .31, .62]), np.array([.62, .75, .89]); t = (1-z)**3.4
    c[:] = zen+(hor-zen)*t[..., None]
    c += (np.array([.35, .33, .28])*np.clip(mu, 0, 1)[..., None]**8*.35+np.array([1, .95, .82])*np.clip(mu, 0, 1)[..., None]**220*1.2)
    return c


def rows(a):
    y0, y1 = a; th = (np.arange(y0, y1)+.5)/H*math.pi; ph = (np.arange(W)+.5)/W*2*math.pi
    e = math.pi/2-th; d = np.stack([np.cos(e)[:, None]*np.sin(ph), np.cos(e)[:, None]*np.cos(ph), np.repeat(np.sin(e)[:, None], W, 1)], -1).astype('f4')
    c = clear(d); mk = d[..., 2] > .035; D = d[mk]; R = 6371.
    if not len(D): return c
    dz = D[:, 2]; hit = lambda h: -R*dz+np.sqrt((R*dz)**2+2*R*h+h*h); t0, t1 = hit(B0), hit(B1); n = 46; T = np.ones(len(D), 'f4'); L = np.zeros((len(D), 3), 'f4')
    jit = np.random.default_rng(y0).uniform(size=len(D)); mu = D @ S; hg = lambda g: (1-g*g)/(1+g*g-2*g*mu)**1.5; phase = .75*hg(.55)+.35*hg(-.15)
    ds = (t1-t0)/n
    for i in range(n):
        t = t0+(i+jit)*ds; p = D*t[:, None]; p[:, 2] = np.sqrt((R+0)**2+t*t+2*R*t*dz)-R; p = p+np.array([13., 4., 0], 'f4'); r = dens(p); m = (r > .004) & (T > .01)
        if not m.any(): continue
        q = p[m]; tau = np.zeros(m.sum(), 'f4')
        for s, w in ((.05, .08), (.14, .12), (.32, .22), (.62, .4)): tau += dens(q+S.astype('f4')*s)*w
        sig = 22.; k = sig*r[m]*np.minimum(ds[m], .12); a = 1-np.exp(-k); h = np.clip((q[:, 2]-B0)/(B1-B0), 0, 1)
        li = (np.exp(-tau*9)*.8+np.exp(-tau*2.2)*.42)*phase[m]*.70; col = li[:, None]*np.array([1.0, .965, .90])*1.05+(.42+.42*h)[:, None]*np.array([.76, .83, .95])*.78
        far = np.clip((t[m]-10)/26, 0, 1)[:, None]**.8; col = col*(1-far)+clear(D[m])*far*1.03
        L[m] += (T[m]*a)[:, None]*col; T[m] *= 1-a
    c[mk] = c[mk]*T[:, None]+L; return c


if __name__ == '__main__':
    ch = [(i, min(i+32, H//2+16)) for i in range(0, H//2+16, 32)]
    with ProcessPoolExecutor(4) as ex: top = np.concatenate(list(ex.map(rows, ch)))
    im = np.empty((H, W, 3), 'f4'); im[:len(top)] = top; im[len(top):] = np.array([.60, .72, .85])                      # низ: дымка у горизонта
    im = gaussian_filter(im, (1.1, 1.1, 0), mode=('nearest', 'wrap', 'nearest'))
    im = np.roll(im, W//4, 1)                                                      # так развёртку читает three.js: восток в середине
    np.save(sys.argv[2], cv2.resize(im, (256, 128), interpolation=cv2.INTER_AREA))
    g = np.clip(im/SCALE, 0, 1); s = np.where(g <= .0031308, g*12.92, 1.055*g**(1/2.4)-.055); s += np.random.default_rng(1).uniform(-.5, .5, s.shape)/255
    cv2.imwrite(sys.argv[1], np.clip(s[..., ::-1]*255, 0, 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 86])
    e = im[:H//2]; th = (np.arange(H//2)+.5)/H*math.pi; w = np.cos(th)*np.sin(th)*(math.pi/H)*(2*math.pi/W); print('E sky', (e*w[:, None, None]).sum((0, 1)))
