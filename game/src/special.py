"""Сооружения, которых нет на карте, но они видны в панорамах: насосная, мачты связи, дымовые трубы, подстанции, опоры ЛЭП.
Места и размеры поставлены на глаз, список в data/specials.json. Выполняется внутри blend.py после extra.py."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..'))


rgb = lambda h: tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))


def sp_tube(q, p0, p1, r0, r1, col, m, n=12, cap=True):
    """Усечённый конус между точками p0 и p1."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); t = p1-p0; L = np.linalg.norm(t); t = t/max(L, 1e-6); e = np.cross(t, (0, 0, 1.) if abs(t[2]) < .9 else (1., 0, 0)); e /= np.linalg.norm(e); f = np.cross(t, e); a = np.arange(n)*2*math.pi/n; R = np.outer(np.cos(a), e)+np.outer(np.sin(a), f)
    A, B = p0+R*r0, p1+R*r1; A2, B2 = np.roll(A, -1, 0), np.roll(B, -1, 0); P = np.stack([A, B, B2, A2], 1)[:, ::-1]; per = 2*math.pi*max(r0, r1)/n; U = np.zeros((n, 4, 2)); k = np.arange(n)
    U[:, 0] = np.column_stack([(k+1)*per, np.zeros(n)]); U[:, 1] = np.column_stack([(k+1)*per, np.full(n, L)]); U[:, 2] = np.column_stack([k*per, np.full(n, L)]); U[:, 3] = np.column_stack([k*per, np.zeros(n)]); q.add(P, U, col, m)
    if cap and r1 > .01: q.add(np.stack([np.broadcast_to(p1, A.shape), B, (B+B2)/2, B2], 1), None, col, m)


def sp_bar(q, a, b, w, col, m='metal'): sp_tube(q, a, b, w, w, col, m, 4, False)


def sp_lattice(q, H, b, t, col, step=None, w=.05, z0=-.3):
    """Решётчатая башня: четыре пояса, раскосы крестом и распорки. col(z) даёт цвет яруса."""
    zs = [z0]; h = lambda z: b+(t-b)*max(z, 0)/H
    while zs[-1] < H-.4: zs.append(min(H, zs[-1]+(step or max(1.2, h(zs[-1])*1.7))))
    for z, y in zip(zs, zs[1:]):
        c = col((z+y)/2); r, s = h(z), h(y); K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for i in range(4):
            (u, v), (u2, v2) = K[i], K[(i+1) % 4]; sp_bar(q, (u*r, v*r, z), (u*s, v*s, y), w, c); sp_bar(q, (u*r, v*r, z), (u2*s, v2*s, y), w*.55, c); sp_bar(q, (u2*r, v2*r, z), (u*s, v*s, y), w*.55, c); sp_bar(q, (u*s, v*s, y), (u2*s, v2*s, y), w*.55, c)


def specials(f):
    I = [i for i in json.load(open(f, encoding='utf8'))['items'] if inr(i['x'], i['y'], 60) or i['kind'] == 'line' and any(inr(x, y, 60) for x, y in i['pts'])]
    if not I: return
    c = coll('Сооружения'); mats = dict(prof=material('prof'), brick=material('brick'), metal=material('metal'), seam=material('seam'), concrete=material('concrete'), wire=material('wire'), plaster=material('plaster'), boards=material('boards'), slate=material('slate'), glassd=material('glassd')); red, whi, gal = (.55, .08, .05), (.82, .82, .80), (.50, .52, .53)
    for n, i in enumerate(I):
        q = Q4(); k = i['kind']; H = i.get('h', 0); nm = i.get('name', k); x, y = i['x'], i['y']; z = float(GZ(x, y)); az = math.radians(90-i.get('az', 0))
        if k == 'booster':                                                                 # круглая насосная: низ в синем профлисте, верх кирпичный, крыша конусом
            r = i['r']; blue = rgb('#2a62b4'); sp_tube(q, (0, 0, -.6), (0, 0, i['base']), r+.12, r+.12, blue, 'prof', 24, False); sp_tube(q, (0, 0, i['base']), (0, 0, H), r, r, rgb('#d8cfc0'), 'brick', 24, False); sp_tube(q, (0, 0, H-.12), (0, 0, H+.10), r+.45, r+.45, blue, 'seam', 24, False); sp_tube(q, (0, 0, H+.10), (0, 0, H+1.9), r+.45, .05, blue, 'seam', 24, False)
            q.add(np.stack([np.zeros((24, 3))+(0, 0, H-.12)]+[np.column_stack([np.cos(a)*(r+.45), np.sin(a)*(r+.45), np.full(24, H-.12)]) for a in [np.arange(24)*math.pi/12+math.pi/12, np.arange(24)*math.pi/12+math.pi/24, np.arange(24)*math.pi/12]], 1), None, blue, 'seam')
            for a in np.arange(0, 6.2, .9): d = np.array([math.cos(a), math.sin(a)]); t = np.array([-d[1], d[0]]); p = d*(r+.02); q.add([[(*(p-t*.5), i['base']+.55), (*(p+t*.5), i['base']+.55), (*(p+t*.5), H-.5), (*(p-t*.5), H-.5)]], None, (.10, .13, .16), 'metal')
            dv = r+.6; sp_tube(q, (0, dv, .8), (0, dv, H+1.6), .32, .32, blue, 'metal', 10); sp_tube(q, (0, dv, H+1.7), (0, dv, H+1.95), .5, .1, blue, 'metal', 10); sp_tube(q, (0, dv, 1.2), (0, r-.2, 1.2), .3, .3, blue, 'metal', 10, False)
        elif k == 'chimney':
            r = i.get('r', .5); br = i.get('mat') == 'brick'; col = rgb(i.get('col', '#8a4a34' if br else '#7d8284'))
            sp_tube(q, (0, 0, -.5), (0, 0, H), r*1.35 if br else r, r*.8 if br else r, col, 'brick' if br else 'metal', 16)
            for zz in np.arange(6, H-1, 6): sp_tube(q, (0, 0, zz), (0, 0, zz+.14), r*(1.35-.55*zz/H)+.05 if br else r+.05, r*(1.35-.55*zz/H)+.05 if br else r+.05, (.16, .15, .15), 'metal', 16)
            if not br: [sp_bar(q, (0, 0, H*.68), (math.cos(a)*H*.38, math.sin(a)*H*.38, -.2), .02, (.10, .10, .10)) for a in (0, 2.094, 4.189)]
        elif k == 'mast':
            b, t = i.get('b', 1.6), i.get('t', .45); rw = i.get('col') == 'redwhite'; sp_lattice(q, H, b, t, (lambda zz: red if int(zz/(H/7)) % 2 == 0 else whi) if rw else (lambda zz: gal), w=.07)
            for zz in i.get('rings', (H-1.6, H-6, H-10.5)):                                 # площадки с антеннами
                w = b+(t-b)*zz/H+.15; [sp_bar(q, (-w, s*w, zz), (w, s*w, zz), .05, gal) or sp_bar(q, (s*w, -w, zz), (s*w, w, zz), .05, gal) for s in (-1, 1)]
                for a in (.4, 2.5, 4.6): d = np.array([math.cos(a), math.sin(a)]); e = np.array([-d[1], d[0]]); p = d*(w+.55); sp_bar(q, (*(d*w*.7), zz), (*p, zz), .035, gal); sp_bar(q, (*p, zz-1.1), (*p, zz+1.1), .04, gal); q.box([p+d*.12-e*.14], [p+d*.12+e*.14], .12, zz-1., zz+1., whi, 'metal')
            sp_tube(q, (0, 0, H), (0, 0, H+3.2), .035, .015, gal, 'metal', 6); q.box([(b+.5, -1.2)], [(b+.5, 1.2)], 2.2, -.3, 2.4, (.62, .64, .64), 'metal')
        elif k == 'tp':                                                                    # трансформаторная будка: кирпичная или железная
            L, W_ = i.get('l', 4.2), i.get('w', 3.2); H = H or 3.4; br = i.get('mat', 'brick') == 'brick'; col = rgb(i.get('col', '#d9d2c6' if br else '#8f979a')); q.box([(-L/2, 0)], [(L/2, 0)], W_, -.5, H, col, 'brick' if br else 'prof'); q.box([(-L/2-.2, 0)], [(L/2+.2, 0)], W_+.4, H, H+.16, (.60, .59, .57), 'concrete')
            dc = rgb(i.get('door', '#5c6a66'))
            for u in (-L*.24, L*.24): q.box([(u-.55, -W_/2-.02)], [(u+.55, -W_/2-.02)], .06, .15, 2.15, dc, 'metal'); q.box([(u-.45, W_/2+.02)], [(u+.45, W_/2+.02)], .06, H-1., H-.55, (.18, .20, .20), 'metal')
            for u in (-.6, 0, .6): sp_tube(q, (u, 0, H+.16), (u, 0, H+.62), .07, .05, (.42, .26, .18), 'metal', 8)
        elif k == 'turret':                                                                # эркер на углу дома с шатром: x, y угол дома, az смотрит наружу
            r = i.get('r', 2.1); zb, zt = i['zb'], i['zt']; col = rgb(i['col']); tr = rgb(i.get('trim', '#b9c2c0')); br = rgb(i.get('tent', '#4a322a')); a = np.arange(8)*math.pi/4+math.pi/8; ring = lambda R, zz: np.column_stack([np.cos(a)*R, np.sin(a)*R, np.full(8, zz)])
            sp_tube(q, (0, 0, zb-.7), (0, 0, zb), r*.80, r, tr, 'boards', 8, False); sp_tube(q, (0, 0, zb), (0, 0, zt), r, r, col, 'boards', 8, False); sp_tube(q, (0, 0, zt-.45), (0, 0, zt), r+.10, r+.38, tr, 'boards', 8, False); sp_tube(q, (0, 0, zt), (0, 0, zt+.45), r+.42, r*.95, br, 'seam', 8); sp_tube(q, (0, 0, zt+.45), (0, 0, zt+i['tent_h']), r*.78, r*.20, br, 'slate', 8); sp_tube(q, (0, 0, zt+i['tent_h']), (0, 0, zt+i['tent_h']+1.5), .03, .01, (.1, .1, .1), 'metal', 5)
            for j in (-1, 0, 1):                                                           # три окна эркера
                b = j*math.pi/4; d = np.array([math.cos(b), math.sin(b)]); e = np.array([-d[1], d[0]]); ap = r*math.cos(math.pi/8); lo, hi = zb+.95, zb+2.75
                for w_, off, c_, m_ in ((.62, .04, tr, 'boards'), (.46, .07, (.05, .06, .07), 'glassd')): p = d*(ap+off); q.add([[(*(p-e*w_), lo-(.62-w_)), (*(p+e*w_), lo-(.62-w_)), (*(p+e*w_), hi+(w_-.46)), (*(p-e*w_), hi+(w_-.46))]], [[(0, 0), (.84, 0), (.84, 1.8), (0, 1.8)]], c_, m_)
        elif k == 'line':                                                                  # линия на решётчатых опорах: точки, у каждой своя отметка земли
            P = np.array(i['pts'], float); G_ = GZ(P[:, 0], P[:, 1]); H = H or 24; arms = i.get('arms', ((H-7.5, 3.4), (H-4.6, 4.4), (H-1.7, 3.0))); T = []
            for j, (px, py) in enumerate(P):
                t = P[min(j+1, len(P)-1)]-P[max(j-1, 0)]; a = math.atan2(t[1], t[0]); T.append((px, py, G_[j], a))
                if not inr(px, py, 60): continue
                o = Q4(); sp_lattice(o, H, 1.7, .45, lambda zz: gal, w=.07)
                for zz, l in arms:
                    for s in (-1, 1): sp_bar(o, (-.4, s*.4, zz), (0, s*l, zz+.25), .05, gal); sp_bar(o, (.4, s*.4, zz), (0, s*l, zz+.25), .05, gal); sp_bar(o, (0, s*.4, zz+1.1), (0, s*l, zz+.25), .04, gal); sp_tube(o, (0, s*l, zz+.25), (0, s*l, zz-1.0), .07, .07, (.42, .30, .22), 'metal', 6, False)
                ob = o.out(f'Опора ЛЭП_{n}_{j}', c, mats); ob.location = (px, py, G_[j]); ob.rotation_euler[2] = a
            for (ax, ay, az_, aa), (bx, by, bz, ba) in zip(T, T[1:]):
                for zz, l in arms:
                    for s in (-1, 1):
                        A = np.array([ax-math.sin(aa)*s*l, ay+math.cos(aa)*s*l, az_+zz-1.]); B = np.array([bx-math.sin(ba)*s*l, by+math.cos(ba)*s*l, bz+zz-1.]); f = np.linspace(0, 1, 15)[:, None]; X_ = A*(1-f)+B*f; X_[:, 2] -= np.linalg.norm(B-A)/150*3.2*4*f[:, 0]*(1-f[:, 0]); [sp_bar(q, a_, b_, .022, (.05, .05, .055), 'wire') for a_, b_ in zip(X_, X_[1:])]
            q.out(nm+' провода', c, mats); continue
        ob = q.out(nm, c, mats); ob.location = (x, y, z); ob.rotation_euler[2] = az; ob['на глаз'] = True
    say('сооружения', len(I))


specials(os.path.join(DATA, 'specials.json') if 'DATA' in globals() else _ROOT+'/game/data/specials.json')
