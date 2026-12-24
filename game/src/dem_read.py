"""ustyug_heights.txt (Terrain Tiles, формат terrarium) -> две сетки высот в метрах, как есть.  python dem_read.py ustyug_heights.txt out.npz"""
import base64, sys
import numpy as np, cv2
Z = {}
for l in open(sys.argv[1], encoding='ascii', errors='ignore'):
    p = l.split()
    if len(p) < 4: print('пустая строка', p[:3]); continue
    im = cv2.imdecode(np.frombuffer(base64.b64decode(p[3]), np.uint8), cv2.IMREAD_COLOR)
    if im is None: print('не картинка', p[:3], base64.b64decode(p[3])[:80]); continue
    Z.setdefault(int(p[0]), {})[int(p[1]), int(p[2])] = im[..., 2]*256.+im[..., 1]+im[..., 0]/256.-32768
out = {}
for z, t in Z.items():
    xs, ys = sorted({k[0] for k in t}), sorted({k[1] for k in t}); A = np.full((256*len(ys), 256*len(xs)), np.nan, 'f4')
    for (x, y), a in t.items(): i, j = (y-ys[0])*256, (x-xs[0])*256; A[i:i+256, j:j+256] = a
    out[f'z{z}'] = A; out[f'o{z}'] = np.array([xs[0], ys[0]]); print(z, len(t), 'плиток', A.shape, 'пусто', int(np.isnan(A).sum()), 'высоты', np.nanpercentile(A, [0, 1, 10, 50, 90, 99, 100]).round(1))
np.savez_compressed(sys.argv[2], **out)
