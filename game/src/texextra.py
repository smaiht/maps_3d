"""Картинки, которых нет в textures.tgz: считаются из имеющихся при первой сборке.  ensure(папка work/tx)"""
import os
def ensure(tx, tr=None):
    if tr: bereza(tr, tx)
    kirpich(tx); berries(tx)
    if tr: ryabina(tr, tx); buryan(tr, tx)


def bereza(tr, tx):
    """Берёза реже, с голым низом ствола, и рябина с тонкими гроздьями: пересчитать поверх trees.tgz один раз. Ягоды на рябину потом добавит berries()."""
    mark = tr+'/.bereza_redkaya1'
    if os.path.exists(mark) or not os.path.exists(tr+'/rowan0_l.bin') or not os.path.exists(tx+'/tw_rowan_a.webp'): return
    import subprocess, sys; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trees4.py'), tr, tx, 'birch', 'rowan'], check=True); open(mark, 'w').write('1'); open(tr+'/.rowan_big2', 'w').write('1'); m = tx+'/.rowan_berries3'; os.path.exists(m) and os.remove(m)


def ryabina(tr, tx):
    """Рябина с листом и гроздьями в натуральную величину: пластинки листвы вдвое крупнее, чем в trees.tgz, и вдвое реже."""
    mark = tr+'/.rowan_big2'
    if os.path.exists(mark) or not os.path.exists(tr+'/rowan0_l.bin'): return
    import sys; old = sys.argv; sys.argv = ['trees4', tr, tx]; import trees4 as T4; sys.argv = old; T4.write('rowan', T4.rowan(), 7.5, 'tw_rowan', 'barko', 1.); open(mark, 'w').write('1')


def buryan(tr, tx):
    """Бурьян: девятая порода в trees3, куртина высокой травы. Рисуется один раз."""
    if os.path.exists(tr+'/weed2_l.bin') and os.path.exists(tx+'/tw_weed_a.webp') or not os.path.exists(tr+'/rowan0_l.bin'): return
    import subprocess, sys; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trees4.py'), tr, tx, 'weed'], check=True)


def kirpich(tx):
    """brickg_c: кирпичная кладка без цвета, с тёмными швами: красится в жёлтый, серый, белёный облицовочный кирпич."""
    p = tx+'/brickg_c.jpg'
    if os.path.exists(p): return
    import cv2, numpy as np
    a = cv2.imread(tx+'/brick_c.jpg').astype('f4'); b = cv2.GaussianBlur(a[..., 2]-a[..., 0], (0, 0), a.shape[0]/1024*1.2); m = np.clip((b-48)/22, 0, 1); g = cv2.GaussianBlur(a[..., 2], (0, 0), a.shape[0]/1024*.8); g = g/np.median(g[m > .9]); v = .40*(1-m)+m*np.clip(.92*(.45+.55*g), 0, 1); cv2.imwrite(p, np.clip(np.dstack([v*.985, v*.995, v])*255, 0, 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 90])


def berries(tx):
    """Рябина в августе вся в красных гроздьях: на веточки дорисованы кисти ягод, жёлтых листьев меньше."""
    p, mark = tx+'/tw_rowan_a.webp', tx+'/.rowan_berries3'
    if os.path.exists(mark) or not os.path.exists(p): return
    from PIL import Image, ImageDraw; import numpy as np
    a = np.asarray(Image.open(p).convert('RGBA')).copy(); c = a[..., :3].astype('f4'); y = (c[..., 0] > c[..., 1]*.98) & (c[..., 1] > c[..., 2]*1.5) & (c[..., 1] > 70); c[y] = c[y]*np.array([.42, .72, .75]); c = c*np.array([.80, .86, 1.02]); a[..., :3] = c.clip(0, 255).astype('u1'); im = Image.fromarray(a); d = ImageDraw.Draw(im); r = np.random.default_rng(5); n = a.shape[0]; q = n//2
    A = a[..., 3] > 128; k = n/1024
    for j in range(2):
        for i in range(4):
            x0, y0, w, h = i*n//4 if a.shape[1] == n else 0, j*q, n//4, q; ys, xs = np.nonzero(A[y0:y0+h, x0:x0+w]); 
            for t in range(2):
                m = int(r.integers(len(xs))); cx, cy = x0+xs[m], y0+ys[m]
                if not (x0+30*k < cx < x0+w-30*k and y0+30*k < cy < y0+h-30*k): continue
                for _ in range(95): u, v = r.normal(0, 19*k, 2); s = 4.6*k*r.uniform(.8, 1.2); g = r.uniform(.72, 1.); d.ellipse((cx+u-s, cy+v*.55-s, cx+u+s, cy+v*.55+s), fill=(int(255*g), int(58*g), int(26*g), 255)); d.ellipse((cx+u-s*.5, cy+v*.55-s*.6, cx+u, cy+v*.55-s*.1), fill=(255, 150, 110, 255))
    im.save(p, lossless=True); open(mark, 'w').write('1')
