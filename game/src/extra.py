"""Вторая часть сцены: заборы, столбы с проводами, мост, железная дорога, местность за краем города. Выполняется внутри blend.py."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..'))
import cv2
REL = np.load(D+'/relief.npy', mmap_mode='r')
def GZ(x, y):
    x, y = np.asarray(x, float)+3584, np.asarray(y, float)+3072; i, j = np.clip(y.astype(int), 0, REL.shape[0]-2), np.clip(x.astype(int), 0, REL.shape[1]-2); u, v = np.clip(x-j, 0, 1), np.clip(y-i, 0, 1); return (REL[i, j]*(1-u)+REL[i, j+1]*u)*(1-v)+(REL[i+1, j]*(1-u)+REL[i+1, j+1]*u)*v


_MZ = {}
def MZ(x, y):
    """Высота самой сетки земли (не рельефа): разметка ложится на асфальт, у перекрёстков рельеф и дорога расходятся на 10-15 см."""
    import shapely; x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel(); out = np.array(GZ(x, y), float); T = np.column_stack([(y+3072)//256, (x+3584)//256]).astype(int)
    for ti, tj in np.unique(T, axis=0):
        f = f'{D}/ground/{ti:02d}_{tj:02d}.npz'; m = np.flatnonzero((T == (ti, tj)).all(1))
        if not _os.path.exists(f): continue
        if f not in _MZ: g = np.load(f); v, F = g['v'], g['f']; _MZ[f] = v, F, shapely.STRtree(shapely.polygons(v[F][:, :, :2]))
        v, F, tr = _MZ[f]; i, j = tr.query(shapely.points(x[m], y[m]), predicate='intersects')
        if not len(i): continue
        P = v[F[j]]; a, b, c = P[:, 0], P[:, 1], P[:, 2]; k = m[i]; d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); u = ((b[:, 1]-c[:, 1])*(x[k]-c[:, 0])+(c[:, 0]-b[:, 0])*(y[k]-c[:, 1]))/d; w = ((c[:, 1]-a[:, 1])*(x[k]-c[:, 0])+(a[:, 0]-c[:, 0])*(y[k]-c[:, 1]))/d; out[k] = a[:, 2]*u+b[:, 2]*w+c[:, 2]*(1-u-w)
    return out


class Q4:
    """Накопитель четырёхугольников: угол (4,3), uv (4,2), цвет, материал."""
    def __init__(s): s.p, s.u, s.c, s.m = [], [], [], []
    def add(s, P, U, C, m): P = np.asarray(P, 'f8').reshape(-1, 4, 3); n = len(P); s.p.append(P); s.u.append(np.broadcast_to(np.asarray(U, 'f8'), (n, 4, 2)) if U is not None else np.zeros((n, 4, 2))); s.c.append(np.broadcast_to(np.asarray(C, 'f8'), (n, 3))); s.m += [m]*1; s.c[-1] = s.c[-1].copy()
    def box(s, a, b, w, z0, z1, C, m):
        """Бруски вдоль отрезков a->b (n,2), ширина w, низ z0 и верх z1 на концах (n,2)."""
        a, b = np.asarray(a, float), np.asarray(b, float); t = b-a; L = np.maximum(np.hypot(*t.T), 1e-6); t = t/L[:, None]; n = np.column_stack([-t[:, 1], t[:, 0]])*w/2; z0, z1 = np.broadcast_to(z0, (len(a), 2)), np.broadcast_to(z1, (len(a), 2)); c = lambda p, z: np.column_stack([p, z]); A = [c(a-n, z0[:, 0]), c(b-n, z0[:, 1]), c(b+n, z0[:, 1]), c(a+n, z0[:, 0]), c(a-n, z1[:, 0]), c(b-n, z1[:, 1]), c(b+n, z1[:, 1]), c(a+n, z1[:, 0])]
        for f, horiz in (((0, 1, 5, 4), 0), ((2, 3, 7, 6), 0), ((1, 2, 6, 5), 1), ((3, 0, 4, 7), 1), ((4, 5, 6, 7), 2)):
            P = np.stack([A[k] for k in f], 1); l = np.full(len(a), w) if horiz == 1 else L; hh = np.full(len(a), w) if horiz == 2 else P[:, 3, 2]-P[:, 0, 2]; U = np.zeros((len(a), 4, 2)); U[:, 1, 0] = U[:, 2, 0] = l; U[:, 2, 1] = U[:, 3, 1] = hh; s.add(P, U, C, m)
    def out(s, name, c, mats, loc=(0, 0, 0), smooth=False):
        P = np.concatenate(s.p); ms = sorted(set(s.m)); mi = np.concatenate([np.full(len(p), ms.index(m)) for p, m in zip(s.p, s.m)]); C = np.concatenate(s.c).repeat(4, 0); V = P.reshape(-1, 3)-np.asarray(loc); u, inv = np.unique(np.round(V, 3), axis=0, return_inverse=True); me = mesh(name, u, inv.ravel(), np.full(len(P), 4), mi, [mats[m] for m in ms], uv=np.concatenate(s.u).reshape(-1, 2), col=np.column_stack([C, np.ones(len(C))]), smooth=smooth); return obj(name, me, c, loc)


def alpha_mat(name, kind, tint=1):
    """Штакетник и сетка: рисунок с прозрачностью 1 x 1 м."""
    n = 256; y, x = np.mgrid[0:n, 0:n]/n; A = np.zeros((n, n), 'f4'); C = np.ones((n, n, 3), 'f4')
    if kind == 'picket': k = (x*8) % 1; A = ((k > .10) & (k < .88) & (y < .97-.05*np.abs(k-.49)*2)).astype('f4'); g = cv2.GaussianBlur(np.random.default_rng(3).standard_normal((n, n)).astype('f4'), (0, 0), sigmaX=1, sigmaY=22); C *= (.86+g[..., None]*1.6+((np.floor(x*8)*37 % 11)/11*.22-.1)[..., None])
    elif kind == 'bars': A = ((np.abs((x*7) % 1-.5) < .075) & (y < .98) | (np.abs(y-.9) < .018) | (np.abs(y-.12) < .018)).astype('f4')
    else: a, b = ((x+y)*16) % 1, ((x-y)*16) % 1; A = ((np.minimum(a, 1-a) < .075) | (np.minimum(b, 1-b) < .075)).astype('f4')
    im = bpy.data.images.new(name, n, n, alpha=True); im.pixels.foreach_set(np.dstack([np.clip(C, 0, 1), A]).astype('f4').ravel()); im.pack(); s = NT(name); t = s.n('ShaderNodeTexImage', image=im); s.l(s.n('ShaderNodeUVMap', uv_map='UV').outputs[0], t.inputs[0]); s.set(s.mix(t.outputs[0], s.attr('Color').outputs[0], 1., 'MULTIPLY'), .85 if kind == 'picket' else .5, metal=0. if kind == 'picket' else .6); s.l(t.outputs['Alpha'], s.p.inputs['Alpha']); return s.m


ROADS = [None]


def fences(Y):
    c = coll('Заборы'); mats = dict(picket=alpha_mat('Штакетник', 'picket'), mesh=alpha_mat('Сетка', 'mesh'), iron=alpha_mat('Прутья', 'bars'), wall=material('plaster'), brick=material('brick'), concrete=material('concrete'), prof=material('prof'), boards=material('boards'), metal=material('metal'), wood=material('soffit')); pal = np.array([(.06, .20, .13), (.05, .17, .11), (.07, .22, .15), (.10, .20, .42), (.30, .045, .05), (.30, .045, .05), (.115, .075, .06), (.115, .075, .06), (.46, .46, .45), (.50, .44, .32), (.12, .30, .28)]); wood = np.array([(.42, .38, .33), (.36, .32, .28), (.33, .29, .25), (.40, .35, .29), (.16, .28, .26), (.45, .27, .13), (.17, .09, .06), (.18, .30, .42)]); pk_ = np.array([(.78, .78, .75), (.80, .80, .77), (.42, .40, .36), (.25, .42, .52), (.30, .50, .42), (.36, .32, .28), (.52, .60, .38)]); T = {}
    import obs
    from scipy.spatial import cKDTree; N_ = pickle.load(open(D+'/net.pkl', 'rb')); S_ = N_['S']; dr_ = np.array([bool(w.get('drive')) for w in N_['W']]); ROADS[0] = cKDTree(S_[dr_[S_[:, 8].astype(int)], :2])
    for pts, sd, kind, *own in obs.fences(Y['F']):
        if not inr(*pts[0], 40): continue
        if own and own[0][0] == 'beton':                                                               # заводской забор: бетонные плиты на цоколе из светлого кирпича, между красными столбами с шатровыми крышками
            _, col, h = own[0]; l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); n = max(1, int(round(l[-1]/7.8))); s = np.linspace(0, l[-1], n+1); P = np.column_stack([np.interp(s, l, pts[:, 0]), np.interp(s, l, pts[:, 1])]); z = GZ(P[:, 0], P[:, 1]); a, b, za, zb = P[:-1], P[1:], z[:-1], z[1:]; q = T.setdefault((int((pts[0, 0]+3584)//256), int((pts[0, 1]+3072)//256)), Q4()); t = (P[-1]-P[0])/max(np.hypot(*(P[-1]-P[0])), 1e-6); m_ = np.array([-t[1], t[0]])
            q.box(a, b, .42, np.column_stack([za-.4, zb-.4]), np.column_stack([za+h*.31, zb+h*.31]), np.array((.56, .53, .46)), 'brick'); q.box(a, b, .16, np.column_stack([za+h*.31, zb+h*.31]), np.column_stack([za+h, zb+h]), np.array(col), 'concrete')
            q.box(P-t*.42, P+t*.42, .84, np.column_stack([z-.4]*2), np.column_stack([z+h+.5]*2), np.array((.50, .29, .21)), 'brick'); C_ = [np.column_stack([P+t*u+m_*v, z+h+.5]) for u, v in ((-.55, -.55), (.55, -.55), (.55, .55), (-.55, .55))]; top = np.column_stack([P, z+h+1.05]); U = np.zeros((len(P), 4, 2)); U[:, 1, 0] = U[:, 2, 0] = 1.1; U[:, 2:, 1] = .8
            for i_ in range(4): q.add(np.stack([C_[i_], C_[(i_+1) % 4], top, top], 1), U, np.array((.45, .46, .47)), 'metal')
            continue
        if own and own[0][0] in ('pillar', 'post', 'posty', 'postw'):                                                    # каменные столбы с железной решёткой: ограда парка Булдакова
            _, col, h = own[0]; own_c = np.array(col); col = own_c if own[0][0] == 'pillar' else np.array(dict(post=(.50, .29, .21), posty=(.56, .46, .28)).get(own[0][0], (.74, .72, .68))); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); n = max(1, int(round(l[-1]/(3.6 if own[0][0] == 'pillar' else 2.8)))); s = np.linspace(0, l[-1], n+1); P = np.column_stack([np.interp(s, l, pts[:, 0]), np.interp(s, l, pts[:, 1])]); z = GZ(P[:, 0], P[:, 1]); a, b, za, zb = P[:-1], P[1:], z[:-1], z[1:]; q = T.setdefault((int((pts[0, 0]+3584)//256), int((pts[0, 1]+3072)//256)), Q4()); t = (P[-1]-P[0])/max(np.hypot(*(P[-1]-P[0])), 1e-6); ph = h*(.74 if own[0][0] == 'pillar' else .9); blk = np.array((.05, .05, .055))
            for w_, z0, z1 in ((.42, -.3, h-.12), (.54, h-.12, h-.04), (.36, h-.04, h+.05)): q.box(P-t*w_/2, P+t*w_/2, w_, np.column_stack([z+z0]*2), np.column_stack([z+z1]*2), col, 'brick' if own[0][0] in ('post', 'posty') else 'wall')
            U = np.zeros((n, 4, 2)); U[:, 1, 0] = U[:, 2, 0] = np.diff(s); U[:, 2:, 1] = 1.; iron_ = own[0][0] == 'pillar'; U[:, 2:, 1] = 1. if iron_ else ph; q.add(np.stack([np.column_stack([a, za+.12]), np.column_stack([b, zb+.12]), np.column_stack([b, zb+ph]), np.column_stack([a, za+ph])], 1), U, blk if iron_ else own_c, 'iron' if iron_ else 'prof')
            for v in (.12, ph-.28, ph): q.box(a, b, .035, np.column_stack([za+v, zb+v]), np.column_stack([za+v+.035, zb+v+.035]), blk, 'metal')
            continue
        l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); n = max(1, int(round(l[-1]/2.5))); s = np.linspace(0, l[-1], n+1); P = np.column_stack([np.interp(s, l, pts[:, 0]), np.interp(s, l, pts[:, 1])]); z = GZ(P[:, 0], P[:, 1]); a, b, za, zb = P[:-1], P[1:], z[:-1], z[1:]; r = np.random.default_rng(sd*7+int(l[-1]*10)); u = r.random(); ty = 'picket' if kind in (2, 4) else 'prof' if kind == 3 else ('picket' if u < .22 else 'prof' if u < .72 else 'boards' if u < .92 else 'mesh') if kind == 0 else ('picket' if u < .25 else 'boards' if u < .5 else 'prof' if u < .62 else 'mesh'); h = dict(picket=1.15, prof=1.8, boards=1.7, mesh=1.4)[ty]+r.uniform(-.1, .2)-(.2 if kind == 4 else 0); col = pal[r.integers(len(pal))] if ty == 'prof' else (pk_[r.integers(len(pk_))] if ty == 'picket' else wood[r.integers(len(wood))] if ty != 'mesh' else np.array((.42, .43, .43))); col = np.array([(.20, .22, .055), (.17, .20, .06), (.22, .22, .08), (.30, .26, .16)][int(u*3.6)]) if kind == 2 else col; ty, col, h = (own[0][0], np.array(own[0][1]), own[0][2]) if own else (ty, col, h); sl = ty == 'slat'; ty = 'picket' if sl else ty; q = T.setdefault((int((pts[0, 0]+3584)//256), int((pts[0, 1]+3072)//256)), Q4()); g = .06; U = np.zeros((n, 4, 2)); U[:, 0, 0] = U[:, 3, 0] = s[:-1]; U[:, 1, 0] = U[:, 2, 0] = s[1:]; U[:, 2:, 1] = 1. if ty in ('picket', 'iron') else h; U = U[..., ::-1].copy() if ty == 'boards' else U
        q.add(np.stack([np.column_stack([a, za+g]), np.column_stack([b, zb+g]), np.column_stack([b, zb+h]), np.column_stack([a, za+h])], 1), U, col, ty); off = np.zeros(2)
        if ty in ('prof', 'picket', 'boards') and ROADS[0] is not None: c_ = P.mean(0); t_ = (P[-1]-P[0])/max(np.hypot(*(P[-1]-P[0])), 1e-6); m_ = np.array([-t_[1], t_[0]]); d_, i_ = ROADS[0].query(c_); off = m_*(-1 if (ROADS[0].data[i_]-c_) @ m_ > 0 else 1)*.065 if d_ < 45 else off   # столбы и лаги со стороны двора, к улице гладкое полотно
        if sl: q.box(P[:-1], P[1:], .05, np.column_stack([z[:-1], z[1:]])+h-.07, np.column_stack([z[:-1], z[1:]])+h+.015, (.10, .10, .11), 'metal')     # рейки в просвет под тёмной верхней планкой
        lean = P+off; a, b = a+off*.75, b+off*.75; q.box(lean-[.04, 0], lean+[.04, 0], .08, np.column_stack([z-.3, z-.3]), np.column_stack([z+h-.04, z+h-.04]), col*.7 if ty in ('picket', 'boards') else col if own and ty == 'mesh' else (.3, .3, .31), 'wood' if ty in ('picket', 'boards') else 'metal')
        if own and ty == 'mesh' and h > 1.25: [q.box(a, b, .04, np.column_stack([za+w, zb+w]), np.column_stack([za+w+.04, zb+w+.04]), col, 'metal') for w in (.3, h-.32, h-.04)]
        if ty not in ('mesh', 'iron', 'wall'): k = np.array([.35, h-.3]); [q.box(a, b, .05, np.column_stack([za+w, zb+w]), np.column_stack([za+w+.07, zb+w+.07]), col*.75, 'wood' if ty != 'prof' else 'metal') for w in k]
    for (j, i), q in T.items(): q.out(f'Заборы_{j:02d}_{i:02d}', c, mats, (-3584+j*256, -3072+i*256, 0))
    say('заборы', len(T))


def poles(Y):
    c = coll('Столбы и провода'); PO, WI = Y['PO'], Y['WI']; k = np.array([inr(x, y, 60) for x, y in PO[:, :2]]); cs = coll('Столбы образцы'); mats = dict(concrete=material('concrete'), wood=material('soffit'), metal=material('metal')); S = []
    for wd in (0, 1):
        q = Q4(); H = 8.2 if wd else 9.3; m = 'wood' if wd else 'concrete'; col = (.30, .26, .22) if wd else (.62, .61, .58); R0, R1 = (.13, .09) if wd else (.14, .09); a = np.arange(8)*math.pi/4; p0, p1 = np.column_stack([np.cos(a)*R0, np.sin(a)*R0, np.full(8, -.6)]), np.column_stack([np.cos(a)*R1, np.sin(a)*R1, np.full(8, H)]); U = np.zeros((8, 4, 2)); U[:, :, 0] = np.column_stack([np.arange(8), np.arange(8)+1, np.arange(8)+1, np.arange(8)])*.1; U[:, 2:, 1] = H; q.add(np.stack([p0, np.roll(p0, -1, 0), np.roll(p1, -1, 0), p1], 1), U, col, m)
        if wd: q.box([(-.2, .17)], [(.2, .17)], .2, -.5, 1.9, (.6, .59, .56), 'concrete')
        # крюки с изоляторами по обе стороны через 0,38 м, у бетонных стальной оголовок и гнутый кронштейн с плоским светильником (Красная, съёмка 2025)
        def tube(P, r, c, mt='metal'):
            P = np.asarray(P, 'f8'); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.array((1., 0, 0)); B = np.cross(T, A); B /= np.linalg.norm(B, axis=1)[:, None]; w = np.arange(6)*math.pi/3; R = P[:, None]+(np.cos(w)[None, :, None]*A+np.sin(w)[None, :, None]*B[:, None])*r
            for i in range(len(P)-1): q.add(np.stack([R[i], np.roll(R[i], -1, 0), np.roll(R[i+1], -1, 0), R[i+1]], 1), None, c, mt)
        for i in range(6):
            s_, z = (1 if i % 2 else -1), H-.12-.19*i; tube([(0, s_*.07, z-.07), (0, s_*.2, z-.07), (0, s_*.2, z)], .011, (.12, .11, .1)); q.box([(0, s_*.2-.03)], [(0, s_*.2+.03)], .06, z-.01, z+.08, (.42, .43, .42), 'metal')
        if not wd: q.box([(0, -.115)], [(0, .115)], .23, H-1.15, H+.02, (.36, .36, .37), 'metal'); tube([(0, .02, H-.9), (0, .02, H+.75), (0, -.03, H+1.05), (0, -.17, H+1.32), (0, -.42, H+1.52), (0, -1.45, H+2.08)], .024, (.33, .33, .34)); tube([(0, -1.4, H+2.05), (0, -1.85, H+2.27)], .075, (.30, .30, .31))
        S.append(q.out(('Столб бетонный', 'Столб деревянный')[wd], cs, mats, smooth=False))
    bpy.context.view_layer.layer_collection.children['Столбы образцы'].exclude = True
    for wd in (0, 1):
        m = k & (PO[:, 4] == wd); A = PO[m]
        if len(A): scatter(('Столбы бетонные', 'Столбы деревянные')[wd], np.column_stack([A[:, :3], np.ones(len(A)), A[:, 3]+np.where(A[:, 5] > 0, 0, math.pi)]), S[wd], c, 1.)
    q = Q4(); W_ = np.array([w for w in WI if k[w[0]] and k[w[1]]]).reshape(-1, 2)
    if len(W_):
        a, b = PO[W_[:, 0]], PO[W_[:, 1]]; ha, hb = np.where(a[:, 4] > 0, 8.12, 9.22), np.where(b[:, 4] > 0, 8.12, 9.22); L = np.hypot(*(b-a)[:, :2].T); ok = L < 60; a, b, ha, hb, L = a[ok], b[ok], ha[ok], hb[ok], L[ok]; ns = 6
        for i in range(6):
            y, dz = (.2 if i % 2 else -.2), -.02-.19*i; na, nb = [np.column_stack([-np.sin(e[:, 3]), np.cos(e[:, 3])])*y*e[:, 5:6] for e in (a, b)]; A3, B3 = np.column_stack([a[:, :2]+na, a[:, 2]+ha+dz]), np.column_stack([b[:, :2]+nb, b[:, 2]+hb+dz]); f = np.linspace(0, 1, ns+1); X_ = A3[:, None]*(1-f)[None, :, None]+B3[:, None]*f[None, :, None]; X_[..., 2] -= (L/36*.75)[:, None]*4*f*(1-f)
            p, r_ = X_[:, :-1].reshape(-1, 3), X_[:, 1:].reshape(-1, 3); w = .010; t = (r_-p)[:, :2]; t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0], np.zeros(len(t))])*w; up = np.array((0, 0, w*1.2)); V3_ = [(n-up/2), (-n-up/2), np.broadcast_to(up, n.shape)]
            for i0, i1 in ((0, 1), (1, 2), (2, 0)): q.add(np.stack([p+V3_[i0], r_+V3_[i0], r_+V3_[i1], p+V3_[i1]], 1), None, (.05, .05, .055), 'metal')
        if len(Y['DR']):
            Q_ = np.array([d for d in Y['DR'] if k[int(d[0])]]).reshape(-1, np.shape(Y['DR'])[1]); pk = PO[Q_[:, 0].astype(int)]; A3, B3 = np.column_stack([pk[:, :2], pk[:, 2]+np.where(pk[:, 4] > 0, 7.9, 9.)]), Q_[:, 1:4]; f = np.linspace(0, 1, 6); X_ = A3[:, None]*(1-f)[None, :, None]+B3[:, None]*f[None, :, None]; X_[..., 2] -= .5*4*f*(1-f); p, r_ = X_[:, :-1].reshape(-1, 3), X_[:, 1:].reshape(-1, 3); w = .009; t = (r_-p)[:, :2]; t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0], np.zeros(len(t))])*w; up = np.array((0, 0, w*1.2)); V3_ = [(n-up/2), (-n-up/2), np.broadcast_to(up, n.shape)]
            for i0, i1 in ((0, 1), (1, 2), (2, 0)): q.add(np.stack([p+V3_[i0], r_+V3_[i0], r_+V3_[i1], p+V3_[i1]], 1), None, (.04, .04, .045), 'metal')
        q.out('Провода', c, dict(metal=material('wire')))
    GH = Y['GH']; GH = GH[[inr(x, y) for x, y in GH[:, :2]]]
    if len(GH):
        s = NT('Поликарбонат'); s.set((.62, .70, .68), .25, spec=.5); s.p.inputs['Alpha'].default_value = .62; q = Q4(); a = np.linspace(0, math.pi, 11); y, z = np.cos(a)*1.5, np.sin(a)**.8*2.1; X2 = np.linspace(-3, 3, 7)
        for j in range(10): q.add([[(-3, y[j], z[j]), (3, y[j], z[j]), (3, y[j+1], z[j+1]), (-3, y[j+1], z[j+1])]], None, (1, 1, 1), 'pc'); [q.add([[(x, y[j], .0), (x, y[j+1], .0), (x, y[j+1], z[j+1]), (x, y[j], z[j])]], None, (1, 1, 1), 'pc') for x in (-3, 3)]; [q.add([[(x-.02, y[j]*1.01, z[j]*1.01), (x+.02, y[j]*1.01, z[j]*1.01), (x+.02, y[j+1]*1.01, z[j+1]*1.01), (x-.02, y[j+1]*1.01, z[j+1]*1.01)]], None, (.75, .76, .77), 'metal') for x in X2]
        q.box([(-3, -1.5), (-3, 1.5)], [(3, -1.5), (3, 1.5)], .08, -.4, .14, (.38, .33, .27), 'wood'); scatter('Теплицы', np.column_stack([GH[:, :3], np.ones(len(GH)), GH[:, 3]]), q.out('Теплица', cs, dict(pc=s.m, metal=material('zinc'), wood=material('soffit'))), c, 1.)
    LA = Y['LA']
    if len(LA) and inr(*LA[len(LA)//2, :2], 500):
        q = Q4(); bk = (.035, .035, .04)
        def tube(x, y, z0, z1, r0, r1, m='metal', col=bk): a = np.arange(8)*math.pi/4; f0, f1 = np.column_stack([x+np.cos(a)*r0, y+np.sin(a)*r0, np.full(8, z0)]), np.column_stack([x+np.cos(a)*r1, y+np.sin(a)*r1, np.full(8, z1)]); q.add(np.stack([f0, np.roll(f0, -1, 0), np.roll(f1, -1, 0), f1], 1), None, col, m)
        tube(0, 0, -.3, .55, .17, .15); tube(0, 0, .55, .75, .15, .07); tube(0, 0, .75, 3.3, .055, .04); tube(0, 0, 3.3, 3.75, .04, .01); tube(0, 0, 3.05, 3.12, .08, .08)
        for y in (-.62, .62): q.box([(0, 0)], [(0, y)], .035, [(3.12, 3.2)], [(3.155, 3.235)], bk, 'metal'); tube(0, y, 3.1, 3.25, .05, .09); tube(0, y, 3.25, 3.62, .10, .17, 'glow', (.80, .80, .76)); tube(0, y, 3.62, 3.68, .20, .20); tube(0, y, 3.68, 3.86, .20, .02)
        lo_ = q.out('Фонарь набережной', cs, dict(metal=material('iron'), glow=material('paint'))); scatter('Фонари набережной', np.column_stack([LA[:, :3], np.ones(len(LA)), LA[:, 3]]), lo_, c, 1.)
    L1 = Y.get('L1', np.zeros((0, 4)))
    if len(L1) and inr(*L1[len(L1)//2, :2], 500):                                         # пешеходная набережная: высокий чугунный столб с одним фонарём
        q = Q4(); bk = (.03, .03, .035)
        def tube1(z0, z1, r0, r1, m='metal', col=bk): a = np.arange(8)*math.pi/4; f0, f1 = np.column_stack([np.cos(a)*r0, np.sin(a)*r0, np.full(8, z0)]), np.column_stack([np.cos(a)*r1, np.sin(a)*r1, np.full(8, z1)]); q.add(np.stack([f0, np.roll(f0, -1, 0), np.roll(f1, -1, 0), f1], 1), None, col, m)
        tube1(-.3, .12, .24, .22); tube1(.12, .95, .20, .13); tube1(.95, 1.05, .15, .15); tube1(1.05, 2.9, .055, .055); tube1(2.9, 4.1, .042, .036); tube1(4.1, 4.2, .07, .07); tube1(4.2, 4.72, .11, .19, 'glow', (.80, .80, .76)); tube1(4.72, 4.78, .23, .23); tube1(4.78, 5.0, .22, .04); tube1(5.0, 5.15, .02, .005)
        scatter('Фонари пешеходной набережной', np.column_stack([L1[:, :3], np.ones(len(L1)), L1[:, 3]]), q.out('Фонарь одинарный', cs, dict(metal=material('iron'), glow=material('paint'))), c, 1.)
    say('столбы', int(k.sum()), 'пролёты', len(W_))


def bridge_rail(N, Y):
    mats = {k: material(k) for k in ('concrete', 'metal', 'wood', 'zinc')}; mats['asphalt'] = bpy.data.materials['Асфальт']; mats['steel'] = material('seam')
    w = next(w for w in N['W'] if w['bridge'] and w['drive']); P = N['X'][w['i']]; h = N['h'][w['i']]; a, b = P[0], P[-1]; L = float(np.hypot(*(b-a))); t = (b-a)/L; n = np.array([-t[1], t[0]])
    if inr(*(a+b)/2, 350):
        q = Q4(); st = np.linspace(-1., L+1, int(L/8)+1); z = np.interp(st, [0, L], [h[0], h[-1]])+1.8*np.sin(np.pi*np.clip(st/L, 0, 1)); A = lambda u: a+st[:-1, None]*t+n*u; B_ = lambda u: a+st[1:, None]*t+n*u; zz = np.column_stack([z[:-1], z[1:]])
        q.box(A(0), B_(0), 8.6, zz-.35, zz+.02, (.5, .5, .5), 'asphalt'); [q.box(A(u), B_(u), 1.6, zz-.4, zz+.24, (.62, .61, .58), 'concrete') for u in (-5.05, 5.05)]; [q.box(A(u), B_(u), .16, zz+.2, zz+.75, (.55, .56, .57), 'zinc') for u in (-4.28, 4.28)]; q.box(A(0), B_(0), 8.0, zz-.62, zz-.34, (.55, .54, .52), 'concrete')
        for u in (-3.1, 3.1): q.box(A(u), B_(u), .34, zz-3.3, zz-.6, (.40, .48, .54), 'metal'); q.box(A(u), B_(u), .8, zz-3.36, zz-3.28, (.40, .48, .54), 'metal')
        for u in (-5.78, 5.78): [q.box(A(u), B_(u), .06, zz+y, zz+y+.06, (.45, .55, .62), 'metal') for y in (.45, .85, 1.28)]
        s2 = np.arange(0, L, 2.); z2 = np.interp(s2, st, z)
        for u in (-5.78, 5.78): c0 = a+s2[:, None]*t+n*u; q.box(c0-t*.04, c0+t*.04, .08, np.column_stack([z2, z2])+.2, np.column_stack([z2, z2])+1.32, (.45, .55, .62), 'metal')
        for s in np.linspace(L*.075, L*.925, 8):
            zt = float(np.interp(s, st, z))-3.36; c0 = a+t*s; zb = min(float(GZ(*c0)), 50.)-1.5; q.box([c0-n*5.2], [c0+n*5.2], 2.2, zt-1.4, zt, (.66, .65, .61), 'concrete'); [q.box([c0-n*(u+1.5)], [c0-n*(u-1.5)], 1.9, zb, zt-1.3, (.64, .63, .59), 'concrete') for u in (-2.9, 2.9)]; q.box([c0-n*6.2], [c0+n*6.2], 3.4, zb-1, max(52.6, zb+2.2), (.55, .54, .50), 'concrete')
        q.out('Мост через Сухону', coll('Мост'), mats); say('мост', round(L), 'м')
    q = Q4(); nr = 0
    for c in Y['rail']:
        k = (np.abs(c[:, 0]) < 9e3); c = c[(c[:, 0] > -3584) & (c[:, 0] < 3328) & (c[:, 1] > -3072) & (c[:, 1] < 3328)]
        if AR: c = c[[inr(x, y, 100) for x, y in c[:, :2]]]
        if len(c) < 3: continue
        l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]); s = np.arange(0, l[-1], .6); p = np.column_stack([np.interp(s, l, c[:, k]) for k in range(3)]); p[:, 2] = np.maximum(GZ(p[:, 0], p[:, 1]), p[:, 2]-.2); d = np.gradient(p[:, :2], axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; nn = np.column_stack([-d[:, 1], d[:, 0]]); zp = np.column_stack([p[:, 2]]*2); q.box(p[:, :2]-nn*1.35, p[:, :2]+nn*1.35, .24, zp-.08, zp+.10, (.24, .20, .17), 'wood'); m = p[::5]; mn = nn[::5]; nr += len(m)*3
        for u in (-.76, .76): e = m[:, :2]+mn*u; zz = np.column_stack([m[:-1, 2], m[1:, 2]]); q.box(e[:-1], e[1:], .072, zz+.10, zz+.28, (.33, .27, .23), 'metal')
    if q.p: q.out('Железная дорога', coll('Железная дорога'), mats)
    say('пути, м', nr)


def outskirts(N):
    import shapely; sys.path.insert(0, os.path.join(HERE_, '..', '..', 'src')); import build_city as bc
    F, fx, fy, fs = N['F']; g = lambda x, y: cv2.remap(F.astype('f4'), ((x-fx)/fs).astype('f4'), ((y-fy)/fs).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); lo = -cv2.dilate(-cv2.erode(F.astype('f4'), np.ones((7, 7))), np.ones((7, 7))); lo = cv2.GaussianBlur(lo, (0, 0), 2.); up = F-lo; rough = cv2.GaussianBlur((F-cv2.GaussianBlur(F.astype('f4'), (0, 0), 2))**2, (0, 0), 3)**.5; el = json.load(open(opt('--osm') or _ROOT+'/work/ustyug.json'))['elements']; wo = [bc.area_of(e) for e in el if e['type'] != 'node' and (e.get('tags', {}).get('natural') == 'wood' or e.get('tags', {}).get('landuse') == 'forest')]; wo = shapely.union_all([w.buffer(0) for w in wo if w is not None and not w.is_empty])
    def axis(a, b):
        r = [b]; s = 32.
        while r[-1] < 11400: r.append(r[-1]+s); s = min(s*1.06, 110.)
        l = [a]; s = 32.
        while l[-1] > -11400: l.append(l[-1]-s); s = min(s*1.06, 110.)
        return np.concatenate([l[:0:-1], np.arange(a, b+1, 32.), r[1:]])
    X_, Y_ = axis(-3584., 3328.), axis(-3072., 3328.); XX, YY = np.meshgrid(X_, Y_); dx = np.maximum(np.maximum(-3584-XX, XX-3328), 0); dy = np.maximum(np.maximum(-3072-YY, YY-3328), 0); dd = np.hypot(dx, dy); S = lambda A: cv2.remap(A.astype('f4'), ((XX-fx)/fs).astype('f4'), ((YY-fy)/fs).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); zf = S(lo); cx, cy = np.clip(XX, -3584, 3327.99), np.clip(YY, -3072, 3327.99); e = GZ(cx, cy); w = np.clip(1-dd/260., 0, 1); w = w*w*(3-2*w); Z = zf*(1-w)+e*w; rv = N['river']; shapely.prepare(rv); ir = shapely.contains_xy(rv, XX, YY); Z = np.where(ir & (dd > 0), np.minimum(Z, 49.), np.where(dd > 0, np.maximum(Z, 51.4), Z)); shapely.prepare(wo); fo = np.clip((S(rough)-1.0)/1.0, 0, 1); fo = np.maximum(fo, shapely.contains_xy(wo, XX, YY))*(~ir); ny, nx = XX.shape; I = np.arange(ny*nx).reshape(ny, nx); qd = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1); mx, my = (X_[:-1]+X_[1:])/2, (Y_[:-1]+Y_[1:])/2; MX, MY = np.meshgrid(mx, my); keep = ~((MX > -3584) & (MX < 3328) & (MY > -3072) & (MY < 3328)); qd = qd[keep]; u, inv = np.unique(qd, return_inverse=True); W4 = np.column_stack([np.zeros(ny*nx), fo.ravel(), ir.ravel()*.5, 1-fo.ravel()])[u]; me = mesh('Окрестности', np.column_stack([XX.ravel(), YY.ravel(), Z.ravel()])[u], inv.ravel(), np.full(len(qd), 4), np.zeros(len(qd)), [bpy.data.materials['Земля']], smooth=True, attrs=dict(w=W4)); c = coll('Окрестности'); obj('Окрестности', me, c)
    a = np.linspace(0, 2*math.pi, 97)[:-1]; R_ = [10400., 16000., 30000., 58000.]; V = np.concatenate([np.column_stack([np.cos(a)*q, np.sin(a)*q, np.full(96, z)]) for q, z in zip(R_, (46., 95., 100., 100.))]); F_ = np.array([(k*96+i, k*96+96+i, k*96+96+(i+1) % 96, k*96+(i+1) % 96) for k in range(3) for i in range(96)]); fm = NT('Лес на горизонте'); fm.set(fm.mix((.17, .215, .245), (.23, .27, .28), fm.ramp(fm.noise(fm.n('ShaderNodeNewGeometry').outputs['Position'], .0007, 5.), .5, .62)), 1., spec=0.); obj('Горизонт', mesh('Горизонт', V, F_.ravel(), np.full(len(F_), 4), np.zeros(len(F_)), [fm.m]), c)
    r = np.random.default_rng(6); st = 11.; gx, gy = np.meshgrid(np.arange(-8200, 8000, st), np.arange(-7700, 8000, st)); P = np.column_stack([gx.ravel(), gy.ravel()])+r.uniform(-4.5, 4.5, (gx.size, 2)); P = P[~((P[:, 0] > -3585) & (P[:, 0] < 3329) & (P[:, 1] > -3073) & (P[:, 1] < 3329))]; far = np.hypot(P[:, 0]/1.0, P[:, 1]); P = P[r.random(len(P)) < np.clip(1.6-far/7000, .35, 1)]
    ch = 30000; f_ = np.concatenate([from_c(X_, Y_, fo, P[i:i+ch]) for i in range(0, len(P), ch)]); z_ = np.concatenate([from_c(X_, Y_, Z, P[i:i+ch]) for i in range(0, len(P), ch)]); k = (r.random(len(P)) < f_*.92) & (z_ > 51.6); P, z_ = P[k], z_[k]; pn = np.sin(P[:, 0]*.006+P[:, 1]*.004)+np.sin(P[:, 0]*.0021-P[:, 1]*.0073)+r.normal(0, .6, len(P)); sp = np.where(pn > -.25, np.where(r.random(len(P)) < .45, 5, 2), 1); hh = r.uniform(12, 20, len(P)); A = np.column_stack([P, z_-.3, hh, r.uniform(0, 6.283, len(P))]); T = bpy.data.objects
    for s, nm in ((1, 'birch'), (2, 'spruce'), (5, 'pine')): scatter(f'Лес вокруг {nm}', A[sp == s], T[nm+'_2'], c, .04)
    say('окрестности', len(qd), 'деревьев вокруг', len(A))


def from_c(X_, Y_, A, P): return cv2.remap(A.astype('f4'), np.interp(P[:, 0], X_, np.arange(len(X_))).astype('f4').reshape(-1, 1), np.interp(P[:, 1], Y_, np.arange(len(Y_))).astype('f4').reshape(-1, 1), cv2.INTER_LINEAR).ravel()


def woodpiles(Y):
    """Поленницы: четыре длины, половина под шифером или досками. Торцы поленьев рисует материал."""
    if not len(Y.get('WP', [])): return
    c = coll('Поленницы'); cs = coll('Поленницы образцы', hide=True); m = NT('Дрова'); uv = m.n('ShaderNodeUVMap', uv_map='UV').outputs[0]; v = m.n('ShaderNodeTexVoronoi', voronoi_dimensions='2D'); m.l(uv, v.inputs['Vector']); v.inputs['Scale'].default_value = 8.2; v.inputs['Randomness'].default_value = .62; ce = m.n('ShaderNodeSeparateColor'); m.l(v.outputs['Color'], ce.inputs[0]); ds = v.outputs['Distance']; ends = m.mix(m.mix((.50, .36, .22), (.30, .21, .13), ce.outputs[0]), (.62, .47, .31), m.f('MULTIPLY', ce.outputs[1], .55)); ring = m.f('MULTIPLY', m.f('ADD', m.f('SINE', m.f('MULTIPLY', ds, 90.)), 1.), .10); col = m.mix(ends, (.14, .09, .06), ring); col = m.mix(col, (.13, .10, .08), m.ramp(ds, .40, .46)); col = m.mix(col, (.012, .010, .008), m.ramp(ds, .50, .58)); bu = m.n('ShaderNodeBump'); bu.inputs['Strength'].default_value = .8; bu.inputs['Distance'].default_value = .03; m.l(m.ramp(ds, .56, .30), bu.inputs['Height']); m.set(col, .92, bu.outputs[0])
    mats = dict(logs=m.m, slate=material('slate'), boards=material('boards'), prof=material('prof')); r = np.random.default_rng(8); src = {}
    for i, L in enumerate((2.5, 3.5, 5., 7.)):
        for k in range(6):
            q = Q4(); n = int(L/.5); x = np.linspace(-L/2, L/2, n+1); H = r.uniform(1.05, 1.5); h = H+np.cumsum(r.normal(0, .035, n+1)); h -= h.mean()-H; h[[0, -1]] -= r.uniform(.0, .3, 2); d = .27; o = r.uniform(0, 9); base = -.25
            for j in (-1, 1):
                for a in range(n): P = [(x[a], j*d, base), (x[a+1], j*d, base), (x[a+1], j*d, h[a+1]), (x[a], j*d, h[a])]; U = [(x[a]+o, base), (x[a+1]+o, base), (x[a+1]+o, h[a+1]), (x[a]+o, h[a])]; q.add([P if j < 0 else P[::-1]], [U if j < 0 else U[::-1]], (1, 1, 1), 'logs')
            for a in range(n): q.add([[(x[a], -d, h[a]), (x[a+1], -d, h[a+1]), (x[a+1], d, h[a+1]), (x[a], d, h[a])]], [[(x[a], 0), (x[a+1], 0), (x[a+1], .54), (x[a], .54)]], (.42, .36, .30), 'boards')
            for e, s in ((0, -1), (n, 1)): P = [(x[e], -d, base), (x[e], d, base), (x[e], d, h[e]), (x[e], -d, h[e])]; q.add([P if s > 0 else P[::-1]], [[(0, 0), (.54, 0), (.54, h[e]), (0, h[e])]], (.42, .36, .30), 'boards')
            if k < 4:                                                                      # навес: шифер, доски или профлист с уклоном
                mt = ('slate', 'boards', 'slate', 'prof')[k]; cl = ((.9, .88, .86), (.40, .36, .31), (.8, .78, .75), (.45, .18, .14))[k]; z0, z1 = h.max()+.05, h.max()+.17; P = [(-L/2-.2, -.42, z0), (L/2+.2, -.42, z0), (L/2+.2, .42, z1), (-L/2-.2, .42, z1)]; U = [(0, 0), (L+.4, 0), (L+.4, .85), (0, .85)]; q.add([P], [U], cl, mt); q.add([[(a, b, z-.03) for a, b, z in P[::-1]]], [U[::-1]], cl, mt)
            src[i, k] = q.out(f'Поленница_образец_{i}{k}', cs, mats).data
    sm = NT('Песок'); ps = sm.n('ShaderNodeNewGeometry').outputs['Position']; nz = sm.noise(ps, 1.7, 4.); sc = sm.mix((.33, .21, .115), (.47, .34, .21), nz); sc = sm.mix(sc, (.22, .145, .085), sm.ramp(sm.noise(ps, 38., 3.), .52, .70)); sm.set(sc, .97); mats['sand'] = sm.m
    for k in range(6, 12):                                                                 # 6-8 куча колотых дров, 9-11 куча песка или земли
        q = Q4(); a_, b_ = r.uniform(1.5, 2.3), r.uniform(1.05, 1.4); H = r.uniform(.8, 1.25) if k < 9 else r.uniform(.45, .8); ph = r.uniform(0, 6.28, 4)
        hill = lambda u, v: H*np.clip(1-np.hypot(u/a_, v/b_)**1.35, 0, 1)*(1+.10*np.sin(3.1*u+ph[0])+.08*np.sin(4.3*v+ph[1]))-.04
        if k < 9:
            m_ = 330; t = r.uniform(0, 6.283, m_); d_ = np.sqrt(r.random(m_))*1.12; u, v = d_*np.cos(t)*a_, d_*np.sin(t)*b_; h = np.maximum(hill(u, v), .02)+r.uniform(-.05, .07, m_)
            for i in range(m_):                                                            # полено: колотая четверть, три длинные грани и два торца
                l_, w_ = r.uniform(.36, .46)/2, r.uniform(.06, .10); az, el, ro = r.uniform(0, 6.283), r.normal(0, .33), r.uniform(0, 6.283); ex = np.array([math.cos(az)*math.cos(el), math.sin(az)*math.cos(el), math.sin(el)]); ey = np.array([-math.sin(az), math.cos(az), 0]); ez = np.cross(ex, ey); tri = [(w_*math.cos(ro+g), w_*math.sin(ro+g)) for g in (0, 2.0, 4.3)]
                A, B = [np.array([u[i], v[i], h[i]])+e*l_*ex+np.outer([p[0] for p in tri], ey)+np.outer([p[1] for p in tri], ez) for e in (-1, 1)]; cl = np.array([(1.25, .98, .62), (1.05, .80, .50), (.80, .62, .42), (.62, .55, .47)][r.integers(4)])*r.uniform(.8, 1.1); o = r.uniform(0, 9)
                for j in range(3): J = (j+1) % 3; q.add([[A[j], B[j], B[J], A[J]]], [[(o, 0), (o+2*l_, 0), (o+2*l_, .15), (o, .15)]], cl, 'boards')
                q.add([[A[2], A[1], A[0], A[0]], [B[0], B[1], B[2], B[2]]], None, cl*1.05, 'boards')
        else:
            gu, gv = np.meshgrid(np.linspace(-1.25*a_, 1.25*a_, 19), np.linspace(-1.25*b_, 1.25*b_, 15)); gz = hill(gu, gv)+r.normal(0, .018, gu.shape)-.02; gz[[0, -1]] = -.25; gz[:, [0, -1]] = -.25; P = np.dstack([gu, gv, gz]); f = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 4, 3); q.add(f(P), None, (1, 1, 1), 'sand')
        src[-1, k] = q.out(f'{"Дрова_куча" if k < 9 else "Песок"}_образец_{k}', cs, mats, smooth=k > 8).data
    n = 0
    for x, y, z, a, L, k in Y['WP']:
        if not inr(x, y): continue
        ob = bpy.data.objects.new(f'{"Поленница" if k < 6 else "Дрова" if k < 9 else "Песок"}_{n:04d}', src[-1 if k > 5 else (2.5, 3.5, 5., 7.).index(L), int(k)]); c.objects.link(ob); ca, sa = math.cos(a), math.sin(a); z0, z1 = float(GZ(x-ca*L/2, y-sa*L/2)), float(GZ(x+ca*L/2, y+sa*L/2)); ob.location = (x, y, (z0+z1)/2); ob.rotation_euler = (0, -math.atan2(z1-z0, L), a); n += 1
    say('поленницы', n)


def yards_things(Y):
    """Сараи с двускатной крышей и грядки (условные), каждый сарай отдельным объектом."""
    c = coll('Сараи'); mats = dict(boards=material('boards'), slate=material('slate'), prof=material('prof'), wood=material('soffit')); n = 0
    for x, y, z, a, L, W_, sd in Y['SH']:
        if not inr(x, y): continue
        own = obs.SHED[int(-1000-sd)] if sd <= -1000 else None; r = np.random.default_rng(int(abs(sd*31+x*7))); q = Q4(); H = own['h'] if own else r.uniform(1.95, 2.35); rh = W_*r.uniform(.24, .38)*(.06 if own and own['t'] in ('flat', 'box') else 1); col = np.array([(.42, .38, .33), (.36, .32, .28), (.47, .40, .31), (.30, .25, .20), (.52, .48, .41)][r.integers(5)])*r.uniform(.8, 1.1); l, w, o = L/2, W_/2, .28; ca, sa = math.cos(a), math.sin(a); cs = [(l*i, w*j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; lo = min(float(GZ(x+u*ca-v*sa, y+u*sa+v*ca)) for u, v in cs)-z-.15
        if own and own['t'] == 'stop':                                                                     # остановка: навес на стойках, задняя и боковые стенки, лавка; зад на -w
            kr = tuple(int((own['c'] or '#3a6a9a')[i:i+2], 16)/255 for i in (1, 3, 5)); st, wl = (.42, .43, .42), (.62, .60, .52); w = max(w, .65); H = 2.35
            for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)): q.box([(i*(l-.05)-.03, j*(w-.08))], [(i*(l-.05)+.03, j*(w-.08))], .06, lo, H, st, 'prof')
            q.box([(-l+.02, -w+.06)], [(l-.02, -w+.06)], .04, .15, H-.25, wl, 'prof'); [q.box([(i*(l-.04), -w+.06)], [(i*(l-.04), w*.35)], .04, .15, H-.25, wl, 'prof') for i in (-1, 1)]
            q.box([(-l-.2, 0)], [(l+.2, 0)], 2*w+.4, H, H+.09, kr, 'prof'); q.box([(-l+.3, -w+.32)], [(l-.3, -w+.32)], .36, .42, .47, (.45, .33, .22), 'wood'); [q.box([(i*(l-.5)-.03, -w+.32)], [(i*(l-.5)+.03, -w+.32)], .3, lo, .42, st, 'prof') for i in (-1, 1)]
            ob = q.out(f'Остановка_{n:05d}', c, mats); ob.location = (x, y, z); ob.rotation_euler[2] = a; n += 1; continue
        if own and own['t'] == 'box': col = np.array([int(own['c'][i:i+2], 16)/255 for i in (1, 3, 5)]) if own['c'] else col          # контейнер, гараж, киоск: стены цвета крыши
        for (x0, y0), (x1, y1) in zip(cs, cs[1:]+cs[:1]): d = math.hypot(x1-x0, y1-y0); q.add([[(x0, y0, lo), (x1, y1, lo), (x1, y1, H), (x0, y0, H)]], [[(0, lo), (d, lo), (d, H), (0, H)]], col, 'boards')
        [q.add([[(i, -w, H), (i, w, H), (i, .02, H+rh), (i, -.02, H+rh)][::(1 if i > 0 else -1)]], [[(0, 0), (W_, 0), (w, rh), (w, rh)]], col, 'boards') for i in (-l, l)]; rm = 'slate' if r.random() < .72 else 'prof'; rc = (.9, .88, .86) if rm == 'slate' else [(.33, .10, .10), (.10, .28, .20), (.30, .24, .20), (.62, .64, .66)][r.integers(4)]; sl = math.hypot(w+o, rh*(w+o)/w)
        if own and own['c']: rc = tuple(int(own['c'][i:i+2], 16)/255 for i in (1, 3, 5)); rm = 'slate' if own['t'] == 'slate' else 'prof'
        for j in (-1, 1): e = (w+o)*j; ze = H-rh*o/w; P = [(-l-o, e, ze), (l+o, e, ze), (l+o, 0, H+rh+.03), (-l-o, 0, H+rh+.03)]; q.add([P if j < 0 else P[::-1]], [[(0, 0), (L+2*o, 0), (L+2*o, sl), (0, sl)]] if j < 0 else [[(0, sl), (L+2*o, sl), (L+2*o, 0), (0, 0)]], rc, rm)
        q.box([(-.42, -w-.03)], [(.42, -w-.03)], .05, .02, 1.75, col*.72, 'boards'); ob = q.out(f'Сарай_{n:05d}', c, mats); ob.location = (x, y, z); ob.rotation_euler[2] = a; n += 1
    b = NT('Огород'); uv = b.n('ShaderNodeUVMap', uv_map='UV').outputs[0]; se = b.n('ShaderNodeSeparateXYZ'); b.l(uv, se.inputs[0]); pos = b.n('ShaderNodeNewGeometry').outputs['Position']; nz = b.noise(pos, 5., 4.); row = b.ramp(b.f('ADD', b.f('SINE', b.f('MULTIPLY', se.outputs[1], 7.4)), b.f('MULTIPLY', b.f('SUBTRACT', nz, .5), 1.6)), -.15, .35); gr = b.mix((.055, .10, .018), (.15, .22, .05), b.noise(pos, 1.3, 2.)); b.set(b.mix((.082, .056, .036), gr, row), .95); q = Q4(); g = 0
    for x, y, z, a, L, W_, sd in Y['BD']:
        if not inr(x, y): continue
        nx, ny = max(2, int(L/1.6)), max(2, int(W_/1.6)); u, v = np.meshgrid(np.linspace(-L/2, L/2, nx+1), np.linspace(-W_/2, W_/2, ny+1)); X_, Y_ = x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a); Z_ = GZ(X_, Y_)+.05; Z_[[0, -1]] -= .12; Z_[:, [0, -1]] -= .12; P = np.dstack([X_, Y_, Z_]); U = np.dstack([u, v+sd % 7]); k = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 4, A.shape[2]); q.add(k(P), k(U), (1, 1, 1), 'bed'); g += 1
    if q.p: q.out('Грядки', c, dict(bed=b.m))
    say('сараи', n, 'грядки', g)


def railings(N):
    """Перила и отбойники, увиденные в панорамах: data/street_notes.json."""
    import shapely; from shapely.geometry import LineString, Point
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'street_notes.json')
    if not os.path.exists(f): return
    X = N['X']; R_ = [(LineString(X[w['i']]), w) for w in N['W'] if w['drive'] and w['s'] == 'asphalt']; c = coll('Перила улиц'); mats = dict(iron=material('paint'), zinc=material('zinc')); tot = 0
    for it in json.load(open(f))['items']:
        P = np.array([((a-46.3034)*54514.63, (b-60.7603)*111425.064) for a, b in it['at']]); l = LineString(P); st = dict(pipe=2.5, bars=2.6, guard=2.0, heat=4.0)[it['kind']]; E = []
        for s_ in np.arange(0, l.length, st):
            q = l.interpolate(s_); t0 = np.array(l.interpolate(min(l.length, s_+3)).coords[0])-np.array(l.interpolate(max(0, s_-3)).coords[0]); g, w = min(R_, key=lambda r_: r_[0].distance(q)); u = g.project(q); m = np.array(g.interpolate(u).coords[0]); a, b = np.array(g.interpolate(max(0, u-1)).coords[0]), np.array(g.interpolate(min(g.length, u+1)).coords[0]); t = (b-a)/max(np.hypot(*(b-a)), 1e-6); t = t if t@t0 > 0 else -t
            if q.distance(g) < 9: E.append(m+np.array([t[1], -t[0]])*(1 if it['side'] == 'R' else -1)*(w['w']/2+it['off']))
        E = np.array(E)
        if len(E) < 3 or not inr(*E[len(E)//2], 200): continue
        z = GZ(E[:, 0], E[:, 1]); a, b = E[:-1], E[1:]; k = np.hypot(*(b-a).T) < st*2.2; a, b, za, zb = a[k], b[k], z[:-1][k], z[1:][k]; zz = np.column_stack([za, zb]); q = Q4(); d = (b-a)/np.hypot(*(b-a).T)[:, None]; post = lambda h, w_, cl, m_: q.box(a-d*w_/2, a+d*w_/2, w_, zz*0+za[:, None]-.3, zz*0+za[:, None]+h, cl, m_)
        if it['kind'] == 'pipe': post(1.02, .08, (.45, .46, .46), 'iron'); [q.box(a, b, .05, zz+v, zz+v+.05, (.45, .46, .46), 'iron') for v in (.50, .97)]
        elif it['kind'] == 'bars': post(1.0, .06, (.72, .70, .64), 'iron'); [q.box(a, b, .035, zz+v, zz+v+.035, (.72, .70, .64), 'iron') for v in (.18, .92)]; [q.box(a+(b-a)*u-d*.01, a+(b-a)*u+d*.01, .02, (za+(zb-za)*u)[:, None]+[.18, .18], (za+(zb-za)*u)[:, None]+[.92, .92], (.72, .70, .64), 'iron') for u in (.14, .28, .42, .56, .70, .84)]
        elif it['kind'] == 'heat':                                                      # теплотрасса: две трубы в оцинковке на бетонных опорах
            nn = np.column_stack([-d[:, 1], d[:, 0]]); q.box(a-d*.15, a+d*.15, 1.1, zz*0+za[:, None]-.3, zz*0+za[:, None]+.32, (.52, .50, .47), 'iron')
            for o_ in (-.32, .32):
                an = np.arange(9)*2*math.pi/8; [q.add(np.stack([np.column_stack([a+nn*(o_+.2*math.cos(t0)), za+.52+.2*math.sin(t0)]), np.column_stack([b+nn*(o_+.2*math.cos(t0)), zb+.52+.2*math.sin(t0)]), np.column_stack([b+nn*(o_+.2*math.cos(t1)), zb+.52+.2*math.sin(t1)]), np.column_stack([a+nn*(o_+.2*math.cos(t1)), za+.52+.2*math.sin(t1)])], 1), None, (.60, .61, .62), 'zinc') for t0, t1 in zip(an[:-1], an[1:])]
        else: post(.72, .10, (.50, .51, .52), 'zinc'); [q.box(a, b, w_, zz+v, zz+v+h, (.62, .63, .64), 'zinc') for v, h, w_ in ((.42, .10, .16), (.52, .10, .10), (.62, .10, .16))]
        q.out({'pipe': 'Перила трубчатые', 'bars': 'Перила с прутьями', 'guard': 'Отбойник', 'heat': 'Теплотрасса'}[it['kind']], c, mats); tot += float(np.hypot(*(b-a).T).sum())
    say('перила по панорамам, м', round(tot))


def embankment(N):
    """Плиты откоса, смотровая площадка с подпорной стенкой, белые столбы оград у соборов и парка."""
    import shapely; from shapely.geometry import LineString
    R = N['REV']; c = coll('Набережная'); r = np.random.default_rng(5); mats = dict(slab=material('concrete'), wall=material('plaster'), iron=material('iron'), lattice=alpha_mat('Решётка ограды', 'mesh'))
    for st in R['strips']:
        E, n, hz, run, zt, fl = st['E'], st['n'], st['hz'], st['run'], st['zt'], st['flat']; net = st['kind'] == 'net'; q = Q4(); du = .75 if net else 1.5; s0 = np.arange(len(E))*1.5; s = np.arange(0, s0[-1]-du, du); at = lambda A, x: np.stack([np.interp(x, s0, A[..., k]) for k in range(A.shape[1])], 1) if A.ndim > 1 else np.interp(x, s0, A)
        if not any(inr(*e) for e in E[::40]): continue
        g = .05 if net else .025; rows = [(fl+k*.5, fl+(k+1)*.5) for k in range(7)]+[(fl+3.55, fl+3.8)] if net else [(k*1.05, (k+1)*1.05) for k in range(3)]+[(None, k) for k in range(8)]
        for a, b in rows:
            ea, eb = at(E, s+g), at(E, s+du-g); na, nb = at(n, s+g), at(n, s+du-g); ha, hb = at(hz, s+g), at(hz, s+du-g); ra, rb = at(run, s+g), at(run, s+du-g); za, zb = at(zt, s+g), at(zt, s+du-g)
            if a is None: a0, a1, b0, b1 = 3.2+ra*b/8, 3.2+ra*(b+1)/8, 3.2+rb*b/8, 3.2+rb*(b+1)/8
            else: a0, a1, b0, b1 = (np.full(len(s), v) for v in (a, b, a, b))
            H = lambda d, h, ru, z: np.where(d <= fl, h-.02*d, h-.02*fl-(h-.02*fl-z)*np.clip((d-fl)/ru, 0, 1)); w = lambda e, m, d, h, ru, z: np.column_stack([e+m*d[:, None], H(d, h, ru, z)+.055]); P = np.stack([w(ea, na, a1-g, ha, ra, za), w(eb, nb, b1-g, hb, rb, zb), w(eb, nb, b0+g, hb, rb, zb), w(ea, na, a0+g, ha, ra, za)], 1); k = r.random(len(s)) < ((.80 if b < fl+3.5 else 1.) if net else .985)
            if np.cross(P[0, 1]-P[0, 0], P[0, 2]-P[0, 0])[2] < 0: P = P[:, ::-1]
            t = r.uniform(.78, 1.02, len(s)); L_ = np.hypot(*(P[:, 1]-P[:, 0])[:, :2].T); U = np.zeros((len(s), 4, 2)); U[:, 1:3, 0] = L_[:, None]; U[:, 2:, 1] = .5 if net else 1.; U += r.uniform(0, 9, (len(s), 1, 2)); base = np.array((.62, .60, .55) if net else (.66, .62, .55)); q.add(P[k], U[k], (base*t[:, None])[k], 'slab')
        if not net:                                                                       # упорная балка по низу откоса и бордюр по верхней кромке
            for a, w_, up, dn in ((fl+run+.2, .55, .16, .7), (np.zeros(len(E)), .22, .12, .3)):
                P = E+n*np.asarray(a)[:, None]; z_ = (zt if up > .15 else hz); k0, k1 = np.arange(0, len(E)-4, 4), np.arange(4, len(E), 4); q.box(P[k0], P[k1], w_, np.column_stack([z_[k0], z_[k1]])-dn, np.column_stack([z_[k0], z_[k1]])+up, (.62, .60, .56), 'slab')
        q.out('Плиты откоса' if not net else 'Решётчатые плиты', c, mats)
    if R.get('quay') and inr(*R['quay']['p'][0], 60):                                     # причал: стенка из ржавого шпунта, бетонная шапка
        q = Q4(); p_ = np.array(R['quay']['p'], float); zq = R['quay']['z']; k = np.arange(len(p_)); e0, e1 = p_, np.roll(p_, -1, 0); o1 = np.ones((len(p_), 2))
        q.box(e0, e1, .22, o1*(zq-4.2), o1*(zq-.05), (.30, .20, .15), 'iron'); q.box(e0, e1, .5, o1*(zq-.25), o1*(zq+.06), (.60, .58, .54), 'slab')
        for j in range(3): t = np.arange(0, np.hypot(*(e1[j]-e0[j])), .8); d_ = (e1[j]-e0[j])/np.hypot(*(e1[j]-e0[j])); nn = np.array([d_[1], -d_[0]]); nn = nn if (p_.mean(0)-e0[j]) @ nn < 0 else -nn; b_ = e0[j]+d_*t[:, None]+nn*.16; q.box(b_, b_+d_*.4, .2, np.full((len(t), 2), zq-4.2), np.full((len(t), 2), zq-.25), (.27, .18, .13), 'iron')
        t3 = lambda a_: (*a_, zq+.05); m_ = (p_[2]+p_[3])/2; C4 = [np.array([t3(p_[0]), t3(p_[1]), t3(p_[2]), t3(m_)]), np.array([t3(p_[0]), t3(m_), t3(p_[3]), t3(p_[4])])]; C4 = [k_ if np.cross(k_[1]-k_[0], k_[2]-k_[0])[2] > 0 else k_[::-1] for k_ in C4]; q.add(np.stack(C4), np.stack([k_[:, :2]/2 for k_ in C4]), (.58, .56, .52), 'slab')
        q.out('Причал', c, mats)
    A, B, m, hp = np.array(R['A'], float), np.array(R['B'], float), np.array(R['m'], float), R['padz']; o_ = (B-A)/np.hypot(*(B-A)); A, B = A-m*.7-o_*.7, B-m*.7+o_*.7                                     # смотровая площадка
    if inr(*A, 100):
        q = Q4(); C_, D_ = B+m*21, A+m*21; col = (.60, .58, .54)
        for a, b in ((A, B), (B, B+m*9), (A, A+m*9)): q.box([a], [b], .42, [(hp-3.6, hp-3.6)], [(hp+.12, hp+.12)], col, 'slab'); q.box([a], [b], .34, [(hp+.12, hp+.12)], [(hp+.86, hp+.86)], (.50, .49, .47), 'slab'); q.box([a], [b], .50, [(hp+.86, hp+.86)], [(hp+.97, hp+.97)], (.68, .66, .62), 'slab')
        q.out('Смотровая площадка', c, mats)
    q = Q4(); nf = 0; W = {w['id']: w for w in N['W']}
    def pillars(l, step=3.0):
        nonlocal nf
        k = max(2, int(l.length/step)); P = np.array([l.interpolate(v).coords[0] for v in np.linspace(0, l.length, k+1)]); z = GZ(P[:, 0], P[:, 1]); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; hh = lambda u, v, w_, m_='wall', cl=(.93, .92, .88): q.box(P-t*w_/2, P+t*w_/2, w_, np.column_stack([z+u]*2), np.column_stack([z+v]*2), cl, m_); hh(-.4, .28, .74); hh(.28, 1.45, .56); hh(1.45, 1.56, .72); hh(1.56, 1.68, .60)
        a, b, zz = P[:-1], P[1:], np.column_stack([z[:-1], z[1:]]); q.box(a, b, .32, zz-.4, zz+.24, (.90, .89, .85), 'wall'); L_ = np.hypot(*(b-a).T); U = np.zeros((len(a), 4, 2)); U[:, 1, 0] = U[:, 2, 0] = L_; U[:, 2:, 1] = 1.; q.add(np.stack([np.column_stack([a, zz[:, 0]+.3]), np.column_stack([b, zz[:, 1]+.3]), np.column_stack([b, zz[:, 1]+1.25]), np.column_stack([a, zz[:, 0]+1.25])], 1), U, (.035, .035, .04), 'lattice'); [q.box(a, b, .04, zz+v, zz+v+.04, (.03, .03, .035), 'iron') for v in (.3, 1.24)]; nf += l.length
    X = N['X']; road = shapely.union_all([LineString(X[w['i']]).buffer(w['w']/2+.6) for w in N['W'] if w['drive']]+[LineString(X[w['i']]).buffer(w['w']/2+.2) for w in N['W'] if not w['drive']]); bl = shapely.union_all([b['g'].buffer(1) for b in N['B'] if b['g'].centroid.distance(shapely.Point(-300, 200)) < 500])
    for sel, off, bx in ((lambda w: w['id'] == 978533139, 9.2, (-305, -130, -160, 45)), (lambda w: w['name'] == 'улица Виноградова', 8.4, (-460, 322, -352, 436))):
        for w in N['W']:
            if not sel(w): continue
            l = LineString(X[w['i']]); mid = l.interpolate(.5, normalized=True); cand = [l.offset_curve(v*off) for v in (-1, 1)]; g = max(cand, key=lambda o: N['river'].distance(o)) if w['id'] == 978533139 else min(cand, key=lambda o: o.centroid.x-o.centroid.y); g = g.intersection(shapely.box(*bx)).difference(road).difference(bl)
            for p in shapely.get_parts(g):
                if p.geom_type == 'LineString' and p.length > 6 and inr(*p.centroid.coords[0], 60): pillars(p)
    if q.p: q.out('Ограды с белыми столбами', c, mats)
    say('набережная: откосы', [round(v['L']) for v in R['strips']], 'ограда, м', round(nf))


NOMARK = np.array([(-793.66, 886.65, 14.), (-775.3, 869.6, 13.5), (-850., 943., 23.), (-826., 917., 27.), (-874., 931., 15.), (-838., 966., 12.)])      # x, y, радиус: здесь разметка нарисована по спутнику в props.py
marked = lambda P: (np.hypot(P[:, None, 0]-NOMARK[None, :, 0], P[:, None, 1]-NOMARK[None, :, 1]) < NOMARK[None, :, 2]).any(1)


def street_things(N):
    """Осевая и зебры на главных улицах, перила на дамбе через овраг."""
    import roads as RD, shapely; from shapely.geometry import LineString
    c = coll('Улицы'); X, h, W = N['X'], N['h'], N['W']; q = Q4(); wh = (.62, .62, .60); on = {}; nm = {}
    for w in W:
        if w['drive'] and w['k'] not in ('service', 'track') and w['name']:
            for i in (w['i'][0], w['i'][-1], *w['i']): nm.setdefault(int(i), {})[w['name']] = max(w['w'], nm.get(int(i), {}).get(w['name'], 0))
    cross = {i: d for i, d in nm.items() if len(d) > 1 and sum(k in RD.MAIN for k in d) > 1}; ip = np.array([X[i] for i in cross]) if cross else np.zeros((0, 2)); hole = N['hole'].buffer(4); shapely.prepare(hole); nz = nd = 0
    for w in W:
        if not w['drive'] or w['s'] != 'asphalt' or w['bridge'] or w['k'] not in ('secondary', 'tertiary', 'trunk', 'primary') and w['name'] not in RD.MAIN: continue
        p = X[w['i']]; z = h[w['i']]; l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); at = lambda s: np.column_stack([np.interp(s, l, p[:, 0]), np.interp(s, l, p[:, 1]), np.interp(s, l, z)]); s = np.arange(2., l[-1]-3.2, 6.)
        if len(s) and w['k'] in ('secondary', 'tertiary', 'trunk', 'primary'):
            a, b = at(s), at(s+2.2); k = np.array([inr(*e[:2]) and not shapely.contains_xy(hole, *e[:2]) for e in a]) & (np.min(np.hypot(a[:, None, 0]-ip[None, :, 0], a[:, None, 1]-ip[None, :, 1]), 1) > 11 if len(ip) else True) & (np.random.default_rng(abs(w['id']) % 9999).random(len(a)) < .86) & ~marked(a); a, b = a[k], b[k]
            if len(a): t = b[:, :2]-a[:, :2]; t /= np.hypot(*t.T)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0], 0*t[:, 0]])*.06; u = np.array((0, 0, .009)); c4 = np.stack([a-n, b-n, b+n, a+n], 1); c4[..., 2] = MZ(c4[..., 0], c4[..., 1]).reshape(c4.shape[:2])+.012; q.add(c4, None, wh, 'mark'); nd += len(a)
        if w['name'] in RD.MAIN:
            for i in cross:
                if i not in w['i']: continue
                s0 = l[list(w['i']).index(i)]; ow = max(v for k, v in cross[i].items() if k != w['name'])/2
                for sg in (-1, 1):
                    s1 = s0+sg*(ow+3.2); s2 = s1+sg*3.6
                    if not (0 < s1 < l[-1] and 0 < s2 < l[-1]): continue
                    a, b = at([min(s1, s2)])[0], at([max(s1, s2)])[0]
                    if not inr(*a[:2]) or shapely.contains_xy(hole, *a[:2]) or marked(a[None])[0]: continue
                    t = (b-a)[:2]; t /= np.hypot(*t); n = np.array([-t[1], t[0], 0])
                    for d in np.arange(-w['w']/2+.5, w['w']/2-.2, .95):                     # полоса лежит на самой земле: по высоте дороги она у перекрёстков повисала
                        e = (n*d)[:2]; f = (n*.2)[:2]
                        for v in range(4): A_, B_ = a[:2]+(b-a)[:2]*v/4, a[:2]+(b-a)[:2]*(v+1)/4; Y_ = np.array([A_+e-f, B_+e-f, B_+e+f, A_+e+f]); q.add([np.column_stack([Y_, MZ(Y_[:, 0], Y_[:, 1])+.02])], None, wh, 'mark')
                    nz += 1
    if q.p: q.out('Разметка', c, dict(mark=material('paint')))
    q = Q4(); nr = 0; bk, orr = (.03, .03, .035), (.62, .20, .05)
    for w in W:                                                                           # дамба Советского проспекта: чёрная решётка с рыжим поручнем
        if w['name'] != 'Советский проспект' or not w['drive']: continue
        ln = LineString(X[w['i']]).intersection(shapely.box(395, -690, 560, -505))
        for g in shapely.get_parts(ln):
            if g.geom_type != 'LineString' or g.length < 5: continue
            for sd in (-1, 1):
                o = g.offset_curve(sd*(w['w']/2+3.0)); s = np.arange(0, o.length, 2.); P = np.array([o.interpolate(k).coords[0] for k in s])
                if len(P) < 3 or not inr(*P[0], 150): continue
                z = GZ(P[:, 0], P[:, 1]); zz = np.column_stack([z[:-1], z[1:]]); A, B_ = P[:-1], P[1:]; q.box(A, B_, .07, zz+1.0, zz+1.06, orr, 'metal'); [q.box(A, B_, .035, zz+v, zz+v+.035, bk, 'metal') for v in (.16, .86)]; t = (B_-A)/np.hypot(*(B_-A).T)[:, None]; q.box(A-t*.03, A+t*.03, .06, np.column_stack([z[:-1]]*2)-.3, np.column_stack([z[:-1]]*2)+1.02, bk, 'metal')
                for k in range(1, 13): f = k/13; C_ = A+(B_-A)*f; zc = z[:-1]+(z[1:]-z[:-1])*f; q.box(C_-t*.008, C_+t*.008, .016, np.column_stack([zc]*2)+.18, np.column_stack([zc]*2)+.88, bk, 'metal')
                nr += len(A)*2
    if q.p: q.out('Перила дамбы', c, dict(metal=material('iron')))
    say('осевая', nd, 'зебры', nz, 'перила, м', nr)


HERE_ = os.path.dirname(os.path.abspath(__file__)); YD = pickle.load(open(D+'/yards.pkl', 'rb')); import obs; [YD.__setitem__(k_, YD[k_][obs.free(YD[k_])]) for k_ in ('WP', 'SH', 'BD', 'GH') if len(YD[k_])]; YD = obs.yard(YD, lambda x, y: float(GZ(x, y))); YD = obs.poles(YD, lambda x, y: float(GZ(x, y))); fences(YD); poles(YD); bridge_rail(N, YD); yards_things(YD); woodpiles(YD); street_things(N); embankment(N) if N.get('REV') else None; railings(N); outskirts(N)
