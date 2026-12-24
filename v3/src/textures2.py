#!/usr/bin/env python3
"""Атласы: вывески, флаги, «комнаты» за стеклом, подтёки, цветы и листва.  python3 textures2.py OUT EZTREE_ASSETS"""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
from textures_util import *


def main():
    O, EZ = sys.argv[1], sys.argv[2]; R = np.random.default_rng(4)
    # ---------------- вывески
    im = Image.new('RGB', (1024, 1024), '#888'); d = ImageDraw.Draw(im)
    T = lambda s, xy, sz, f, col, w=None, anchor='mm', st=0, sc=None: text(d, s, xy, sz, f, col, w, anchor, st, sc)
    # Альбион: низ слева (0..512, 512..1024)
    x = np.linspace(0, 1, 512)[None]; y = np.linspace(0, 1, 512)[:, None]; bg = np.dstack([110+45*y+20*x, 135+40*y+10*x, 190+15*y+0*x]).astype('u1'); im.paste(Image.fromarray(np.broadcast_to(bg, (512, 512, 3)).copy()), (0, 512))
    for i in range(7):
        cx, cy = R.uniform(10, 500), R.uniform(540, 1000)
        for k in range(3): d.arc([cx-40+k*9, cy-60+k*9, cx+40-k*9, cy+60-k*9], R.uniform(0, 360), R.uniform(200, 500), fill='#8fa8d8', width=5)
    T('ТОРГОВЫЙ ДОМ', (256, 630), 80, 'sans', '#f4f4f8', 400); T('Альбион', (258, 830), 235, 'pt', '#eef0f6', 470, st=12, sc='#f4f5fa'); T('Альбион', (258, 830), 235, 'pt', '#14161c', 470)
    # три афиши: низ справа
    for i, (h, body, c0, c1) in enumerate((('АТЕЛЬЕ', ['ПАРИКМАХЕРСКАЯ', '', 'МАСТЕРСКАЯ', 'ХУДОЖЕСТВЕННОЙ', 'КОВКИ', '', 'ФОТО'], '#e9b7bd', '#a92c56'), ('', ['КОВРЫ', 'ПАЛАСЫ', 'ДОРОЖКИ', 'ТЮЛЬ (ткани)', 'ПОРТЬЕРЫ', 'ТКАНИ'], '#e6b3b7', '#2d2f63'), ('ДЕТСКИЕ ТОВАРЫ', ['Коляски', 'Кроватки', 'Игрушки', 'Одежда'], '#e59fa8', '#262a5c'))):
        keep = im.crop((512, 512, 512+i*170, 1024)); X0 = 512+i*170; d.rectangle([X0, 512, X0+170, 1024], fill=c0)
        if i == 1: d.pieslice([X0-60, 470, X0+110, 640], 0, 360, fill='#3f9a6a'); d.pieslice([X0+60, 460, X0+230, 630], 0, 360, fill='#3a5fb0'); d.ellipse([X0+45, 520, X0+135, 610], fill='#d9d4cc')
        if i == 2: d.ellipse([X0-30, 500, X0+140, 610], fill='#2f7fc8'); T('ДЕТСКИЕ', (X0+55, 540), 26, 'pt', '#fff', 100); T('ТОВАРЫ', (X0+55, 568), 26, 'pt', '#fff', 90); d.ellipse([X0+100, 600, X0+150, 660], fill='#6b4038'); d.ellipse([X0+20, 930, X0+80, 990], outline='#3b4a7a', width=5); d.rectangle([X0+95, 935, X0+155, 985], outline='#8a5a3a', width=5)
        if i == 0: d.ellipse([X0+10, 530, X0+70, 600], fill='#2b1d1d'); T(h, (X0+110, 620), 30, 'pt', c1, 110)
        y0 = 660 if i else 665
        for j, s in enumerate(body): T(s, (X0+88, y0+j*(44 if i else 36)), 34 if i else 24, 'pt', c1, 155)
        im.paste(keep, (512, 512))
    # баннер «Трапеzа»: верх слева
    d.rectangle([0, 0, 512, 512], fill='#a9cdb0'); 
    for i in range(70): a, b = R.uniform(0, 512), R.uniform(0, 512); q = R.uniform(14, 50); d.ellipse([a-q, b-q*1.8, a+q, b+q*1.8], outline=('#c6e2cb', '#8fbf9b')[i % 2], width=5)
    d.rectangle([0, 0, 511, 511], outline='#6b6a33', width=8); T('Трапеzа', (256, 330), 200, 'script', '#fdf5f2', 430, st=16, sc='#fdf5f2'); T('Трапеzа', (256, 330), 200, 'script', '#b8262c', 430); d.ellipse([275, 90, 375, 210], fill='#fdf5f2', outline='#b8262c', width=10); d.rectangle([295, 170, 355, 240], fill='#fdf5f2', outline='#b8262c', width=8)
    for i, (c, s) in enumerate((('#efe6e4', ['Трапеzа', 'РЕЖИМ РАБОТЫ', '', '10-15', 'сб 11-15']), ('#f0e4e2', ['Ресторан', 'на Успенской', '', '9-18', '9-16']))):
        X0 = 512+256*i; d.rectangle([X0, 0, X0+256, 512], fill=c)
        for j, t in enumerate(s): T(t, (X0+128, 80+j*92), 70 if j != 1 else 40, 'script' if j < 1 else 'pt', '#b8262c' if j != 1 else '#55423f', 210)
    im.save(f'{O}/banner_c.jpg', quality=86)
    # ---------------- флаги 1147/867: четыре столбца
    im = Image.new('RGB', (1024, 1024), '#e6e7e6'); d = ImageDraw.Draw(im)
    for i in range(4):
        keep = im.crop((0, 0, i*256, 1024)) if i else None; X0 = i*256; d.rectangle([X0, 0, 1024, 1024], fill='#e6e7e6')
        if i in (0, 2):
            c = '#2f55a4'; d.rectangle([X0, 0, X0+256, 1024], fill='#d9dcdd')
            for yy in list(range(-20, 300, 62))+list(range(820, 1060, 62)):
                for xx in range(X0-20, X0+280, 62): d.ellipse([xx, yy, xx+46, yy+46], outline=c, width=9); d.ellipse([xx+15, yy+15, xx+31, yy+31], fill=c)
            vt = Image.new('RGBA', (330, 210), (0, 0, 0, 0)); dv = ImageDraw.Draw(vt); text(dv, 'ВЕЛИКИЙ', (165, 60), 84, 'slav', '#c2452f', 320); text(dv, 'УСТЮГ', (165, 150), 84, 'slav', '#c2452f', 300); vt = vt.rotate(75, expand=True); im.paste(vt, (X0+15, 245), vt)
            d.ellipse([X0+18, 560, X0+238, 880], fill='#4d5a5a')
            for a in range(0, 360, 45): a_ = math.radians(a); d.ellipse([X0+128+62*math.cos(a_)-24, 720+95*math.sin(a_)-34, X0+128+62*math.cos(a_)+24, 720+95*math.sin(a_)+34], outline='#d5dbd8', width=7)
            d.ellipse([X0+98, 685, X0+158, 755], fill='#d5dbd8')
        else:
            d.rectangle([X0, 0, X0+256, 1024], fill='#e8d9a0'); d.polygon([(X0, 0), (X0+256, 0), (X0+256, 220), (X0, 330)], fill='#d98a35'); d.polygon([(X0, 330), (X0+256, 220), (X0+256, 420), (X0, 560)], fill='#7fb04a')
            vt = Image.new('RGBA', (560, 130), (0, 0, 0, 0)); text(ImageDraw.Draw(vt), 'ВЕЛИКИЙ УСТЮГ', (280, 65), 96, 'slav', '#2c4f9c', 540); vt = vt.rotate(90, expand=True); im.paste(vt, (X0+90, 400), vt); d.polygon([(X0, 960), (X0+256, 900), (X0+256, 1024), (X0, 1024)], fill='#b9362c')
            for k in range(5): d.ellipse([X0+18, 420+k*105, X0+88, 505+k*105], outline=('#3e79b8', '#b9362c')[k % 2], width=9)
        if keep: im.paste(keep, (0, 0))
    im.save(f'{O}/banner2_c.jpg', quality=84)
    # ---------------- комнаты за стеклом 4 x 2
    n = 256; at = np.zeros((512, 1024, 3)); yy, xx = np.mgrid[0:n, 0:n]/n
    def curtain(lo, hi, f, seed): r = np.random.default_rng(seed); ph = sum(np.sin(xx*2*math.pi*f*k+r.uniform(0, 6))*w for k, w in ((1, .5), (1.7, .35), (3.1, .2))); v = lo+(hi-lo)*(.5+.42*ph)*(1-.25*yy); return np.dstack([v*1.0, v*.985, v*.94])
    dark = np.dstack([.050+.05*(1-yy), .055+.055*(1-yy), .062+.055*(1-yy)]); dark += .03*np.exp(-(((xx-.65)/.16)**2+((yy-.45)/.2)**2))[..., None]
    blind = lambda lo, hi, m: (lambda s: np.dstack([s, s, s*.97]))(lo+(hi-lo)*(np.abs(np.sin(xx*math.pi*m))**.6)*(1-.2*yy))
    dark = dark*1.35
    A = [dark, curtain(.36, .68, 7, 1), np.where(((xx < .27+.05*yy) | (xx > .75-.04*yy))[..., None], curtain(.25, .55, 9, 2), dark), np.where((np.abs(np.sin(xx*math.pi*11)) > .55)[..., None], blind(.22, .42, 11), dark),
         curtain(.36, .68, 6, 5), dark*2.2+.04, None, blind(.35, .6, 12)]
    shop = dark*1.5+np.array([.05, .035, .02]); 
    for cx, cy in ((.25, .3), (.7, .25), (.5, .62)): shop = shop+np.array([.8, .55, .28])*np.exp(-(((xx-cx)/.06)**2+((yy-cy)/.05)**2))[..., None]*.7+np.array([.25, .15, .07])*np.exp(-(((xx-cx)/.2)**2+((yy-cy)/.2)**2))[..., None]
    shop = np.where((yy > .72)[..., None], shop+np.array([.16, .10, .07])*(1+.6*np.sin(xx*40))[..., None], shop); A[6] = shop
    pl = np.exp(-(((xx-.3)/.12)**2+((yy-.86)/.1)**2)) > .4+.3*np.sin(xx*70)*np.sin(yy*60); A[0] = np.where(pl[..., None], np.array([.10, .17, .07]), A[0])
    for i, a in enumerate(A): r = 1-i//4; at[r*n:(r+1)*n, (i % 4)*n:(i % 4+1)*n] = a
    cv2.imwrite(f'{O}/glass_c.jpg', np.clip(at[..., ::-1]*255, 0, 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 88])
    # ---------------- ржавые подтёки (альфа)
    h, w = 128, 512; z = noise_(w, h, 1.8, 1, 5, 9); z2 = noise_(w, h, 1.2, 2, 9, 10); a = np.clip((z*.6+z2*.35-.15)*1.1, 0, 1)*np.clip(1.15-np.linspace(0, 1, h)[:, None]*.9, 0, 1)*.85
    Image.fromarray((np.dstack([np.full((h, w, 3), 255.), a*255])).astype('u1')).save(f'{O}/stain_a.webp', quality=80)
    # ---------------- белая штукатурка с отслоениями
    p = cv2.imread(f'{O}/plaster_c.jpg')/255.; z = noise_(1024, 1024, 2.3, 1, 2, 77)+.25*noise_(1024, 1024, 1.0, 1, 1, 78); m = ss(2.05, 2.25, z)[..., None]; e = ss(1.7, 2.05, z)[..., None]*(1-m)
    p = p*(1-.10*e); p = p*(1-m)+m*(np.array([.50, .60, .68])*(1+.12*noise_(1024, 1024, 1.0, 1, 1, 79)[..., None])); cv2.imwrite(f'{O}/plasterw_c.jpg', np.clip(p*255, 0, 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 84])
    # ---------------- клумбы: 5 кустиков 256 x 256 с альфой
    at = Image.new('RGBA', (1280, 256), (0, 0, 0, 0)); S = 3
    for v in range(5):
        c = Image.new('RGBA', (256*S, 256*S), (0, 0, 0, 0)); q = ImageDraw.Draw(c); cen = (128*S, 250*S)
        def leaf(a, l, w_, col, base=cen, j=8):
            pts = [(base[0]+l*t*math.cos(a)+w_*math.sin(math.pi*t)**.8*math.cos(a+math.pi/2)*s, base[1]-l*t*math.sin(a)-w_*math.sin(math.pi*t)**.8*math.sin(a+math.pi/2)*s) for s, ts in ((1, np.linspace(0, 1, j)), (-1, np.linspace(1, 0, j))) for t in ts]; q.polygon(pts, fill=col)
        sh = lambda h, k: tuple(int(np.clip(int(h[i:i+2], 16)*k, 0, 255)) for i in (1, 3, 5))+(255,)
        if v == 0:                                                                  # цинерария серебристая: рассечённые листья
            for i in range(70):
                a = R.uniform(.15, math.pi-.15); l = R.uniform(60, 215)*S; k = R.uniform(.72, 1.12); col = sh('#a9b9b6', k)
                for t in np.linspace(.25, 1, 7):
                    b = (cen[0]+l*t*math.cos(a), cen[1]-l*t*math.sin(a)); [leaf(a+s*.85, 26*S*(1.2-t*.5), 5.5*S, col, b, 6) for s in (-1, 1)]
                q.line([cen, (cen[0]+l*math.cos(a), cen[1]-l*math.sin(a))], fill=sh('#8d9d98', k), width=5*S)
        elif v == 4:                                                                # трава
            for i in range(110): a = R.normal(math.pi/2, .32); leaf(a, R.uniform(80, 245)*S, R.uniform(1.6, 3.2)*S, sh(('#72853f', '#8a9654', '#5f7336')[i % 3], R.uniform(.75, 1.15)), (cen[0]+R.uniform(-95, 95)*S, cen[1]), 5)
        else:
            for i in range(120): leaf(R.uniform(.1, math.pi-.1), R.uniform(50, 200)*S, R.uniform(8, 15)*S, sh('#4c6b34', R.uniform(.6, 1.15)))
            pal = {1: ('#c2263f', '#d8405a', '#a51d35'), 2: ('#7a6cc4', '#9184d6', '#6152ab'), 3: ('#d9661c', '#e88a2a', '#b8431a')}[v]
            for i in range({1: 95, 2: 120, 3: 105}[v]):
                a = R.uniform(.08, math.pi-.08); l = R.uniform(.35, 1)*205*S*(.75+.25*math.sin(a)); px, py = cen[0]+l*math.cos(a)*.98, cen[1]-l*math.sin(a)-14*S; rr = {1: 13.5, 2: 10.5, 3: 12.5}[v]*S*R.uniform(.75, 1.1); col = pal[i % 3]; nn = {1: 5, 2: 14, 3: 11}[v]; o = R.uniform(0, 6)
                for kk, rad in ((R.uniform(.8, 1.05), 1.), (R.uniform(.95, 1.2), .62)):
                    for m_ in range(nn): t = o+m_*2*math.pi/nn+kk; e_ = rr*rad*(.62 if nn < 6 else .34); X, Y_ = px+rr*rad*.55*math.cos(t), py+rr*rad*.55*math.sin(t)*.8; q.ellipse([X-e_, Y_-e_*.85, X+e_, Y_+e_*.85], fill=sh(col, kk))
        at.paste(c.resize((256, 256), Image.LANCZOS), (v*256, 0))
    bleed(at.resize((1024, 256), Image.LANCZOS)).save(f'{O}/veg_a.webp', quality=82)
    # ---------------- листва: из ez-tree (MIT), осина перекрашена в летнюю зелень
    for nme, src in (('leafa', 'aspen'), ('leafb', 'ash'), ('leafc', 'pine')):
        im = np.asarray(Image.open(f'{EZ}/leaves/{src}_color.png').convert('RGBA').resize((512, 512), Image.LANCZOS)).astype(float)/255; rgb = im[..., :3]
        if src == 'aspen': l = rgb @ [.4, .5, .1]; g = np.dstack([.40*l**1.05, .60*l**.95, .17*l**1.1])*1.12; rgb = g*(.9+.25*(rgb[..., :1]-rgb[..., 1:2]))
        if src == 'ash': rgb = rgb*np.array([1.05, .95, .85])
        if src == 'pine': l = rgb @ [.4, .5, .1]; rgb = np.dstack([.72*l+.02, .92*l+.03, .98*l+.05])
        bleed(Image.fromarray((np.dstack([np.clip(rgb, 0, 1), im[..., 3]])*255).astype('u1'))).save(f'{O}/{nme}_a.webp', quality=82)
    for nme, src in (('barkb', 'birch'), ('barko', 'oak')):
        Image.open(f'{EZ}/bark/{src}_color_1k.jpg').convert('RGB').resize((256, 512), Image.LANCZOS).save(f'{O}/{nme}_c.jpg', quality=82)


main()
