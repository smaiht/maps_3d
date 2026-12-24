#!/usr/bin/env python3
"""Каркас города из OpenStreetMap: здания, дороги, вода, зелень -> model/*.glb + viewer.html

  python3 build_city.py ustyug.json            # весь город + центр
  python3 build_city.py ustyug.json --houses houses   # подменить дома своими GLB

Нужно: pip install numpy shapely mapbox-earcut
Данные: (c) участники OpenStreetMap, ODbL. Высоты в OSM есть у ~2% домов, остальное оценка.
"""
import argparse, base64, collections, gzip, hashlib, json, math, os, struct, sys
import numpy as np
import mapbox_earcut as earcut
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import linemerge, polygonize, unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
LAT0, LON0 = 60.7603, 46.3034                 # Советский пр. / Красный пер.
BBOX = (60.735, 46.24, 60.79, 46.36)
KX = 111412.84*math.cos(math.radians(LAT0)) - 93.5*math.cos(3*math.radians(LAT0))
KY = 111132.92 - 559.82*math.cos(2*math.radians(LAT0)) + 1.175*math.cos(4*math.radians(LAT0))
FLOOR = 3.0
RIVER_Z = -5.0                                 # условно: рельефа в данных нет


def xy(lat, lon):
    return ((lon-LON0)*KX, (lat-LAT0)*KY)


X0, Y0 = xy(BBOX[0], BBOX[1]); X1, Y1 = xy(BBOX[2], BBOX[3])
PLATE = box(X0, Y0, X1, Y1)

# ---------------------------------------------------------------- разбор OSM

def line_of(geom):
    return [xy(p['lat'], p['lon']) for p in geom if p]


def fix(poly):
    if not poly.is_valid:
        poly = shapely.make_valid(poly)
    if poly.geom_type == 'GeometryCollection':
        poly = unary_union([g for g in poly.geoms if g.geom_type in ('Polygon', 'MultiPolygon')])
    return poly


def polys(g):
    if g.is_empty:
        return []
    if g.geom_type == 'Polygon':
        return [g]
    if hasattr(g, 'geoms'):
        return [p for q in g.geoms for p in polys(q)]
    return []


def area_of(e):
    """Полигон из way или multipolygon-relation (метры, локальные координаты)."""
    if e['type'] == 'way':
        c = line_of(e.get('geometry', []))
        if len(c) < 4 or c[0] != c[-1]:
            return None
        return fix(Polygon(c))
    if e['type'] == 'relation':
        rings = {'outer': [], 'inner': []}
        for m in e.get('members', []):
            if m['type'] == 'way' and m.get('geometry'):
                c = line_of(m['geometry'])
                if len(c) > 1:
                    rings['inner' if m.get('role') == 'inner' else 'outer'].append(LineString(c))
        def join(ls):
            return unary_union(list(polygonize(linemerge(ls) if len(ls) > 1 else ls))) if ls else Polygon()
        out = join(rings['outer'])
        return fix(out.difference(join(rings['inner']))) if not out.is_empty else None
    return None

# ---------------------------------------------------------------- сетка

class Mesh:
    """Плоские нормали, цвет на вершину, id здания на вершину."""
    def __init__(self):
        self.p, self.n, self.c, self.b = [], [], [], []

    def tris(self, v, color, bid=-1):
        v = np.asarray(v, float).reshape(-1, 3, 3)
        if not len(v):
            return
        n = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0])
        l = np.linalg.norm(n, axis=1)
        ok = l > 1e-9
        v, n = v[ok], n[ok]/l[ok][:, None]
        k = len(v)*3
        self.p.append(v.reshape(-1, 3)); self.n.append(np.repeat(n, 3, 0))
        self.c.append(np.tile(np.asarray(color, float), (k, 1))); self.b.append(np.full(k, bid))

    def arrays(self):
        if not self.p:
            return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0)
        return tuple(np.concatenate(a) for a in (self.p, self.n, self.c, self.b))


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))


def shade(c, k):
    return tuple(min(1, max(0, x*k)) for x in c)


def ring(coords):
    c = np.asarray(coords)[:, :2]
    return c[:-1] if np.allclose(c[0], c[-1]) else c


def flat_tris(poly, zfun, up=True):
    """Триангуляция полигона; zfun(x,y)->z."""
    out = []
    for p in polys(poly):
        rs = [ring(p.exterior.coords)] + [ring(i.coords) for i in p.interiors]
        rs = [r for r in rs if len(r) >= 3]
        if not rs:
            continue
        v = np.concatenate(rs); ends = np.cumsum([len(r) for r in rs]).astype(np.uint32)
        idx = earcut.triangulate_float64(v, ends).reshape(-1, 3)
        z = np.array([zfun(x, y) for x, y in v])
        t = np.column_stack([v, z])[idx]
        cr = (t[:, 1, 0]-t[:, 0, 0])*(t[:, 2, 1]-t[:, 0, 1])-(t[:, 1, 1]-t[:, 0, 1])*(t[:, 2, 0]-t[:, 0, 0])
        flip = cr < 0 if up else cr > 0
        t[flip] = t[flip][:, ::-1]
        out.append(t)
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def wall_tris(r, z0, z1):
    """Стены по кольцу r (CCW -> нормали наружу)."""
    a = np.asarray(r); b = np.roll(a, -1, 0)
    t = []
    for (ax, ay), (bx, by) in zip(a, b):
        t += [[(ax, ay, z0), (bx, by, z0), (bx, by, z1)], [(ax, ay, z0), (bx, by, z1), (ax, ay, z1)]]
    return np.array(t).reshape(-1, 3, 3)


def ccw(r):
    x, y = r[:, 0], r[:, 1]
    return r if np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y) > 0 else r[::-1]


def extrude(mesh, poly, z0, z1, wall, roof, bid=-1):
    for p in polys(poly):
        mesh.tris(wall_tris(ccw(ring(p.exterior.coords)), z0, z1), wall, bid)
        for i in p.interiors:
            mesh.tris(wall_tris(ccw(ring(i.coords))[::-1], z0, z1), wall, bid)
        if roof is not None:
            mesh.tris(flat_tris(p, lambda x, y: z1), roof, bid)


def mrr(poly):
    """Мин. описанный прямоугольник: центр, ось длинной стороны, длина, ширина."""
    r = np.array(poly.minimum_rotated_rectangle.exterior.coords)[:4]
    e1, e2 = r[1]-r[0], r[2]-r[1]
    l1, l2 = np.hypot(*e1), np.hypot(*e2)
    if l1 < l2:
        e1, l1, l2 = e2, l2, l1
    return r.mean(0), e1/max(l1, 1e-9), l1, l2


def gable(mesh, poly, z, wall, roof, bid, pitch, hip=False):
    c, u, L, W = mrr(poly)
    v = np.array([-u[1], u[0]]); o = 0.35
    h = (W/2+o)*pitch
    def P(a, b, zz):
        q = c+u*a+v*b
        return (q[0], q[1], zz)
    a, b = L/2+o, W/2+o
    e = z-o*pitch*0.6
    ra = a-min(b, a*0.98) if hip else a
    A, B, C, D = P(-a, -b, e), P(a, -b, e), P(a, b, e), P(-a, b, e)
    R0, R1 = P(-ra, 0, e+h), P(ra, 0, e+h)
    mesh.tris([[A, B, R1], [A, R1, R0], [C, D, R0], [C, R0, R1]], roof, bid)
    if hip:
        mesh.tris([[B, C, R1], [D, A, R0]], roof, bid)
    else:
        a2 = L/2
        for s in (1, -1):
            p, q, r = P(s*a2, -W/2*s, z-0.02), P(s*a2, W/2*s, z-0.02), P(s*a2, 0, e+h-0.03)
            mesh.tris([[p, q, r]], wall, bid)
    mesh.tris(np.array([[A, B, C], [A, C, D]])[:, ::-1], shade(roof, .6), bid)
    return h


def hipped(mesh, poly, z, roof, bid, pitch):
    """Вальма для сложных контуров: внутренний отступ, скаты триангуляцией кольца."""
    for p in polys(poly):
        p = p.simplify(0.4)
        lo, hi = 0.0, 40.0
        for _ in range(18):
            m = (lo+hi)/2
            if p.buffer(-m, join_style=2).is_empty:
                hi = m
            else:
                lo = m
        d = min(lo*0.93, 7.0)
        top = p.buffer(-d, join_style=2).simplify(0.2)
        if d < 0.5 or top.is_empty:
            mesh.tris(flat_tris(p, lambda x, y: z), roof, bid); continue
        h = d*pitch
        slope = p.difference(top)
        tb = top.buffer(0.05)
        mesh.tris(flat_tris(slope, lambda x, y: z+h if tb.contains(Point(x, y)) else z), roof, bid)
        mesh.tris(flat_tris(top, lambda x, y: z+h), roof, bid)

# ---------------------------------------------------------------- окна и детали фасада

def windows(mesh, poly, bid, rows, step=2.9, w=1.05, glass='#51606b', frame='#f4f1ea', arch=False, free=None, pil=None, h=0):
    """Окна по наружным стенам. rows: [(низ, высота), ...]. free(x, y) -> False, если там соседний дом."""
    C, T, N, Z = [], [], [], []; strips = []
    for p in polys(poly):
        r = ccw(ring(p.exterior.coords))
        for a, b in zip(r, np.roll(r, -1, 0)):
            d = b-a; L = float(np.hypot(*d))
            if L < 2.4:
                continue
            t = d/L; n = np.array([t[1], -t[0]]); k = max(1, int(round((L-.8)/step)))
            if pil and L > 6:
                for i in range(k+1):
                    strips.append((a+t*(.35+(L-.7)*i/k), t, n))
            for i in range(k):
                q = a+t*L*(i+.5)/k
                if free is None or free(q+n*.9):
                    for z0, hh in rows:
                        C.append(q); T.append(t); N.append(n); Z.append((z0, hh))
    g, f = rgb(glass), rgb(frame) if frame else None
    if C:
        C, T, N, Z = map(np.array, (C, T, N, Z))
        def quad(off, w2, e0, e1, col):
            P = C+N*off; A, B = P-T*w2/2, P+T*w2/2; z0, z1 = Z[:, 0]-e0, Z[:, 0]+Z[:, 1]+e1
            q = lambda a, z: np.column_stack([a, z])
            mesh.tris(np.stack([q(A, z0), q(B, z0), q(B, z1), q(A, z0), q(B, z1), q(A, z1)], 1), col, bid)
        def fan(off, r, e1, col):
            P = C+N*off; z1 = Z[:, 0]+Z[:, 1]+e1; an = np.linspace(0, math.pi, 6)
            pt = [np.column_stack([P+T*r*math.cos(x), z1+r*math.sin(x)]) for x in an]; o = np.column_stack([P, z1])
            for a, b in zip(pt[:-1], pt[1:]):
                mesh.tris(np.stack([o, a, b], 1), col, bid)
        if f:
            quad(.05, w+.36, .18, .06 if arch else .22, f)
            if arch: fan(.05, w/2+.18, .06, f)
        quad(.1, w, 0, 0, g)
        if arch: fan(.1, w/2, 0, g)
    if strips:
        for q, t, n in strips:
            P = q+n*.13; A, B = P-t*.24, P+t*.24
            mesh.tris([[(*A, .5), (*B, .5), (*B, h)], [(*A, .5), (*B, h), (*A, h)]], rgb(pil), bid)


def lip(mesh, poly, z0, z1, d, col, bid):
    """Карниз или пояс: узкая полка вокруг контура."""
    q = poly.buffer(d, join_style=2)
    extrude(mesh, q.difference(poly.buffer(-.05, join_style=2)), z0, z1, col, col, bid)


def box_at(mesh, c, t, n, a, b, w, d, z0, z1, wall, top, bid):
    p = c+t*a+n*b
    q = Polygon([p-t*w/2-n*d/2, p+t*w/2-n*d/2, p+t*w/2+n*d/2, p-t*w/2+n*d/2])
    extrude(mesh, q, z0, z1, wall, top, bid); return q


def pediment(mesh, c, t, n, w, z, rise, depth, wall, roof, bid, dark, win=True):
    """Треугольный фронтон на уличной стороне: щипец и два ската вглубь крыши."""
    f = c+n*.12; k = c-n*depth
    A, B, T = (*(f-t*w/2), z), (*(f+t*w/2), z), (*f, z+rise)
    A2, B2, T2 = (*(k-t*w/2), z), (*(k+t*w/2), z), (*k, z+rise)
    mesh.tris([[A, B, T]], wall, bid)
    mesh.tris([[B, B2, T2], [B, T2, T], [A2, A, T], [A2, T, T2]], roof, bid)
    if win:
        r = min(1.1, rise*.45); f2 = f+n*.07; an = np.linspace(0, math.pi, 8); o = (*f2, z+rise*.22)
        pt = [(*(f2+t*r*math.cos(x)), z+rise*.22+r*math.sin(x)) for x in an]
        mesh.tris([(o, a, b) for a, b in zip(pt[:-1], pt[1:])], dark, bid)


def semi(mesh, c, t, n, r, z, col, bid):
    """Полукруглый аттик."""
    an = np.linspace(0, math.pi, 9); f, k = c+n*.12, c-n*.3
    a = [(*(f+t*r*math.cos(x)), z+r*.85*math.sin(x)) for x in an]; b = [(*(k+t*r*math.cos(x)), z+r*.85*math.sin(x)) for x in an]
    mesh.tris([((*f, z), p, q) for p, q in zip(a[:-1], a[1:])], col, bid); mesh.tris([((*k, z), q, p) for p, q in zip(b[:-1], b[1:])], col, bid)
    mesh.tris([x for p, q, u, v in zip(a[:-1], a[1:], b[:-1], b[1:]) for x in ((p, u, v), (p, v, q))], shade(col, .9), bid)

# ---------------------------------------------------------------- этажность

SMALL = {'garage', 'garages', 'shed', 'roof', 'service', 'pavilion', 'hut'}


def guess_floors(t, poly):
    """Оценка этажности, когда в OSM её нет. Правило проверяется на домах с известной этажностью."""
    kind = t['building']; a = poly.area
    _, _, L, W = mrr(poly)
    if kind in SMALL:
        return 1
    if kind in ('industrial', 'warehouse', 'hangar', 'retail', 'commercial'):
        return 2 if kind == 'commercial' and a > 250 else 1
    if kind in ('kindergarten', 'office', 'college', 'public', 'dormitory', 'train_station'):
        return 2
    if kind == 'school':
        return 3
    if kind == 'house':
        return 1
    if kind == 'apartments' or (kind == 'residential' and a > 540):
        if a < 540:
            return 2 if a > 160 else 1
        if W > 30:
            return 5 if a > 700 else 3
        return 5 if L > 60 else (3 if L > 39 else 2)
    if kind == 'residential':
        return 2 if a > 165 else 1
    return 3 if 44 < L < 60 and W < 18 and a > 540 else (2 if 260 < a < 1200 and W < 19 else 1)   # building=yes


def levels_tag(t):
    try:
        v = float(t.get('building:levels', '').replace(',', '.'))
        return v if 0 < v < 40 else None
    except ValueError:
        return None


PAL = dict(wall='#ece4d6', wall5='#dcdad3', wood='#d9c3a0', ind='#c9ccca', shed='#c8b79c',
           roof='#a4654d', roof5='#8f8f8c', roofind='#9aa3a6', roofshed='#8b7f73', church='#f7f4ec',
           croof='#6d8a72', gold='#d9a92f', drum='#f7f4ec')
PAL = {k: rgb(v) for k, v in PAL.items()}
SURE, KNOWN, GUESS = '#2f8f5b', '#2f8f5b', '#e0863a'


def style(t, poly, fl):
    kind = t['building']; a = poly.area; old = math.hypot(poly.centroid.x, poly.centroid.y) < 950        # исторический центр
    _, _, L, W = mrr(poly)
    rect = a/max(L*W, 1e-6) > 0.86
    if kind in SMALL or (kind == 'yes' and a < 45):
        return 'shed', PAL['shed'], PAL['roofshed'], ('gable' if rect and a < 90 else 'flat'), 0.38
    if kind in ('industrial', 'warehouse', 'hangar') or (kind == 'yes' and a > 900 and fl <= 2 and not old):
        return 'ind', PAL['ind'], PAL['roofind'], ('gable' if rect and W < 24 else 'flat'), 0.22
    if fl >= 4:
        return 'block', PAL['wall5'], PAL['roof5'], 'flat', 0
    if kind == 'house' or (a < 200 and fl <= 1):
        return 'house', PAL['wood'], PAL['roof'], ('gable' if rect else 'hip'), 0.62
    if W > 26 and not old:
        return 'big', PAL['wall'], PAL['roofind'], 'flat', 0
    return 'town', PAL['wall'], PAL['roof'], ('hipr' if rect else 'hip'), 0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('osm'); ap.add_argument('--houses'); ap.add_argument('--out', default=os.path.join(HERE, '..'))
    A = ap.parse_args()
    data = json.load(open(A.osm)); els = data['elements']
    import landmarks as LM
    OBS = json.load(open(os.path.join(HERE, 'observed.json'), encoding='utf8'))          # записано глазами с панорам и спутника Яндекса
    LNK = json.load(open(os.path.join(HERE, 'links.json'), encoding='utf8')) if os.path.exists(os.path.join(HERE, 'links.json')) else {}

    build, water, green, wood, roads, trees, fences, hard = [], [], [], [], [], [], [], []
    for e in els:
        t = e.get('tags', {})
        if 'building' in t:
            g = area_of(e)
            if g is None or g.is_empty or g.area < 4:
                continue
            build.append((e, t, g)); continue
        n, lu, le = t.get('natural'), t.get('landuse'), t.get('leisure')
        if e['type'] == 'node':
            if n == 'tree':
                trees.append(xy(e['lat'], e['lon']))
            continue
        if t.get('highway') and t.get('area') != 'yes':
            c = line_of(e.get('geometry', []))
            if len(c) > 1:
                roads.append((t, LineString(c)))
            continue
        if t.get('barrier') in ('fence', 'wall'):
            c = line_of(e.get('geometry', []))
            if len(c) > 1:
                fences.append(LineString(c))
            continue
        if t.get('waterway') in ('stream',):
            water.append(LineString(line_of(e['geometry'])).buffer(1.5)); continue
        g = area_of(e)
        if g is None or g.is_empty:
            continue
        g = g.intersection(PLATE)
        if n == 'water':
            water.append(g)
        elif n in ('wood', 'scrub') or lu == 'forest':
            wood.append(g)
        elif le in ('park', 'pitch', 'stadium') or lu in ('grass', 'meadow', 'cemetery') or n == 'grassland':
            green.append(g)
        elif t.get('highway') and t.get('area') == 'yes':
            hard.append(g)

    W = unary_union(water).buffer(0)
    build = [(e, t, g) for e, t, g in build if PLATE.intersects(g)]

    # --- проверка правила этажности на домах, где она известна
    hit = near = tot = 0; conf = collections.Counter()
    for e, t, g in build:
        lv = levels_tag(t)
        if lv:
            q = guess_floors(t, g); tot += 1; hit += q == round(lv); near += abs(q-lv) <= 1; conf[(int(lv), q)] += 1
    print('правило этажности: точно %d/%d, ±1 этаж %d/%d' % (hit, tot, near, tot), dict(conf))

    # --- здания
    own = {}
    if A.houses and os.path.isdir(A.houses):
        for f in os.listdir(A.houses):
            if f.endswith('.glb'):
                own[f[:-4]] = os.path.join(A.houses, f)
    B, info, slots = Mesh(), [], {}
    tree = STRtree([g for _, _, g in build])
    streets = [(t.get('name') or str(i), l) for i, (t, l) in enumerate(roads) if t['highway'] in ('primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'trunk', 'pedestrian')]
    stree = STRtree([l for _, l in streets])

    def free_of(i):
        def free(q):
            p = Point(q)
            return not any(j != i and build[j][2].contains(p) for j in tree.query(p))
        return free

    def front(g):
        """Уличная сторона дома: середина стены, направление, нормаль, длина."""
        r = ccw(ring(g.exterior.coords)); best = None
        for a, b in zip(r, np.roll(r, -1, 0)):
            d = b-a; L = float(np.hypot(*d))
            if L < 4: continue
            t = d/L; n = np.array([t[1], -t[0]]); m = (a+b)/2; p = Point(m+n*3)
            q = stree.geometries[stree.nearest(p)].distance(p)-.35*L
            if best is None or q < best[0]: best = (q, m, t, n, L)
        return best[1:]

    def corner(g):
        r = ring(g.exterior.coords); best = None
        for v in r:
            p = Point(v); ds = {}
            for j in stree.query(p.buffer(45)):
                nm, l = streets[j]; ds[nm] = min(ds.get(nm, 99), l.distance(p))
            q = sum(sorted(list(ds.values())+[99, 99])[:2])
            if best is None or q < best[0]: best = (q, v)
        return best[1]
    known = 0
    for e, t, g in build:
        key = e['type']+'_'+str(e['id']); bid = len(info)
        lv = levels_tag(t); addr = ' '.join(x for x in (t.get('addr:street'), t.get('addr:housenumber')) if x)
        nm = t.get('name') or ''
        rec = dict(k=key, a=addr, n=nm)
        if str(e['id']) in LNK:
            rec['l'] = LNK[str(e['id'])]
        cx, u, L, Wd = mrr(g)
        if key in own:
            slots[key] = dict(c=[float(cx[0]), float(cx[1])], ang=float(math.atan2(u[1], u[0])), L=float(L), W=float(Wd))
            rec.update(s='own'); info.append(rec); continue
        if e['id'] in LM.CHURCHES:
            spec = LM.CHURCHES[e['id']]
            LM.church(B, g, spec, bid, PAL, sys.modules[__name__])
            rec.update(n=spec.get('name') or nm or 'Церковь', s='obsc' if spec.get('o') else 'church')
            if spec.get('o'): rec.update(o=spec['o'], w=spec['src'])
            info.append(rec); continue
        ob = OBS.get(str(e['id']), {}); seen = 'fl' in ob
        fl = ob.get('fl') or lv or guess_floors(t, g)
        kind, wall, roof, shape, pitch = style(t, g, fl)
        near_c = np.hypot(*cx) < 950
        if seen:
            wall = rgb(ob['wall']); kind = 'town' if kind in ('shed', 'ind', 'big', 'house') else kind
            if shape == 'flat' and fl < 4: shape = 'hip'
            if shape == 'gable' or kind == 'town' and g.area/max(L*Wd, 1e-6) > .86: shape = 'hipr'
            pitch = .42
        elif kind not in ('shed', 'ind'):
            j = .95+.1*((e['id']*7919 % 101)/101); wall = shade(wall, j); roof = shade(roof, j)
        if 'roof' in ob: roof = rgb(ob['roof'])
        h = fl*FLOOR+0.6
        if kind == 'shed':
            h = 2.6
        elif kind == 'ind' and not lv:
            h = 6.0
        rec.update(s='obs' if seen else 'osm' if lv else 'est', f=max(1, int(fl))); known += bool(lv)
        if seen: rec.update(o=ob['o'], w=ob['src'])
        if 'roof' in ob: rec['r'] = 1
        simple = g.geom_type == 'Polygon' and not g.interiors
        if shape in ('gable', 'hipr') and simple:
            gg = g.minimum_rotated_rectangle
            extrude(B, gg, 0, h, wall, None, bid); gable(B, gg, h, wall, roof, bid, pitch, hip=shape == 'hipr')
        elif shape == 'flat' or (shape == 'gable' and not simple):
            extrude(B, g, 0, h, wall, roof, bid)
            if kind == 'block':
                inner = g.buffer(-0.4, join_style=2)
                if not inner.is_empty:
                    extrude(B, g.difference(inner), h, h+0.7, wall, shade(wall, .92), bid)
        else:
            extrude(B, g, 0, h, wall, None, bid); hipped(B, g, h, roof, bid, 1.0 if ob.get('shape') == 'mans' else pitch)
        info.append(rec)
        # --- окна и отделка. У осмотренных домов по записям, у остальных условно
        if kind in ('shed', 'ind'):
            continue
        body = g.minimum_rotated_rectangle if shape in ('gable', 'hipr') and simple else g
        n = max(1, int(fl)); fh = (h-.6)/n; free = free_of(bid)
        sill = [(.55+i*fh+fh*.24, min(fh*.5, 2.6)) for i in range(n)]
        if seen or near_c or fl >= 3:
            windows(B, body, bid, sill, step=ob.get('step', 2.9 if fl < 4 else 3.1), w=1.05 if kind != 'house' else .9, free=free, arch=bool(ob.get('arch')),
                    frame=ob.get('frame', '#f4f1ea') if (seen or near_c) and kind != 'block' else None, pil='#f6f3ec' if ob.get('pil') else None, h=h-.4)
        if seen or (near_c and kind == 'town'):
            lip(B, body, h-.32, h-.02, .2, shade(wall, 1.08) if not seen else rgb('#f4f1ea'), bid)
        if seen:
            tr = rgb('#f4f1ea'); dk = rgb('#51606b'); m, tt, nn, FL = front(body)
            if ob.get('low') and n > 1:
                ring_low = body.buffer(.06, join_style=2).difference(body.buffer(-.02, join_style=2)); extrude(B, ring_low, 0, fh+.35, rgb(ob['low']), tr, bid)
                windows(B, body.buffer(.06, join_style=2), bid, sill[:1], step=ob.get('step', 2.9), free=free, arch=bool(ob.get('arch')), frame=ob.get('frame', '#f4f1ea'))
            elif n > 1:
                lip(B, body, fh+.3, fh+.48, .1, tr, bid)
            if ob.get('ped'):
                w = min(FL*.42, 12); pediment(B, m, tt, nn, w, h-.02, w*.2, min(6, w*.6), wall, roof, bid, dk)
            if ob.get('att'):
                semi(B, m, tt, nn, 1.7, h, tr, bid)
                for s in (-1, 1): box_at(B, m, tt, nn, s*(FL/2-.9), -.35, 1.5, .9, h, h+1.15, tr, tr, bid)
            if ob.get('mez'):
                w = min(FL*.45, 9); q = box_at(B, m, tt, nn, 0, -3.4, w, 6.6, h-.1, h+2.6, wall, None, bid); gable(B, q, h+2.6, wall, roof, bid, .35)
                windows(B, q, bid, [(h+.7, 1.3)], step=2.9); pediment(B, m, tt, nn, w, h+2.55, 1.5, 6, wall, roof, bid, dk, False)
            cyl = None
            if ob.get('corner'): cyl = (*corner(body), 4.6 if n > 1 else 3.4, *ob['corner'])
            if ob.get('round'): cyl = (-45.5, -38.0, 7.2, ob['round'][1], ob['round'][0])          # ротонда во дворе, контур есть в OSM
            if cyl:
                px, py, rr, rc, wc = cyl; hc = h+.5
                if ob.get('corner'):                    # угол скруглён: центр цилиндра сдвинут внутрь дома
                    v = np.array([body.centroid.x-px, body.centroid.y-py]); v /= np.hypot(*v); px, py = np.array([px, py])+v*rr*.95
                cp = LM.ngon(px, py, rr, 20); extrude(B, cp, 0, hc, rgb(wc), None, bid)
                if ob.get('low'): extrude(B, LM.ngon(px, py, rr+.06, 20), 0, fh+.35, rgb(ob['low']), tr, bid)
                windows(B, LM.ngon(px, py, rr+.08, 8), bid, sill, step=9, w=1.3, arch=True, free=lambda q: not body.contains(Point(q)) and free(q))
                LM.lathe(B, px, py, [(rr*1.06, hc-.15), (rr*1.06, hc), (rr*.93, hc+rr*.3), (rr*.62, hc+rr*.55), (rr*.25, hc+rr*.68), (.05, hc+rr*.72)], rgb(rc), bid, 20)

    # --- земля, вода, дороги, зелень
    G = Mesh()
    WD = dict(trunk=9, primary=9, secondary=8, tertiary=7.5, unclassified=6, residential=5.5, living_street=5, service=3.5, raceway=5)
    PD = dict(footway=1.8, path=1.2, steps=2, track=2.6, pedestrian=4, cycleway=2)
    allb = unary_union([g for _, _, g in build])
    br = [LineString(l) for t, l in roads if t.get('bridge') == 'yes']
    main_r = unary_union([l.buffer(WD[t['highway']]/2, join_style=1, quad_segs=3) for t, l in roads if t['highway'] in WD]+hard).intersection(PLATE)
    paths = unary_union([l.buffer(PD[t['highway']]/2, cap_style=2, quad_segs=2) for t, l in roads if t['highway'] in PD]).intersection(PLATE)
    main_l = main_r.difference(W); paths = paths.difference(W).difference(main_r)
    land = PLATE.difference(W)
    core = W.buffer(-9, join_style=1, quad_segs=2)
    bank = W.difference(core)
    gr = unary_union(green).difference(W) if green else Polygon()
    wd = unary_union(wood).difference(W) if wood else Polygon()
    gr = gr.difference(wd)
    z = lambda v: (lambda x, y: v)
    G.tris(flat_tris(land.simplify(.2), z(0)), rgb('#c9ccb4'))
    cb = core.buffer(.05)
    shapely.prepare(cb)
    G.tris(flat_tris(bank, lambda x, y: RIVER_Z if cb.contains(Point(x, y)) else 0.0), rgb('#c9c2ae'))
    G.tris(flat_tris(core, z(RIVER_Z)), rgb('#6f9fb5'))
    G.tris(flat_tris(gr, z(.125)), rgb('#a9bf8a')); G.tris(flat_tris(wd, z(.125)), rgb('#8fae7c'))
    G.tris(flat_tris(paths.simplify(.1), z(.25)), rgb('#d8ccb0')); G.tris(flat_tris(main_l.simplify(.1), z(.375)), rgb('#8d8f92'))
    for t, l in roads:                                # мосты через воду
        if t['highway'] in WD:
            q = l.buffer(WD[t['highway']]/2, cap_style=2).intersection(W)
            if q.area > 30:
                extrude(G, q, -.9, .375, rgb('#b9b7b0'), rgb('#8d8f92'))
    side = Mesh()
    for a, b in zip([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], [(X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)]):
        side.tris(wall_tris(np.array([a, b]), -12, RIVER_Z if False else 0)[:2], rgb('#a59c86'))
    G.p += side.p; G.n += side.n; G.c += side.c; G.b += side.b
    for l in fences:
        c = np.array(l.intersection(PLATE).coords) if l.intersection(PLATE).geom_type == 'LineString' else []
        for a, b in zip(c[:-1], c[1:]) if len(c) else []:
            t = wall_tris(np.array([a, b]), 0, 1.6)
            G.tris(np.concatenate([t[:2], t[:2][:, ::-1]]), rgb('#9b9384'))

    # --- деревья: в OSM нанесены почти только массивы леса, точки внутри расставлены сеткой
    # Площадь Ленина, Комсомольский сквер и соборный двор - по виду сверху, дворы - условная россыпь
    rng = np.random.default_rng(7); pts = [(x, y, 8.0, 'd') for x, y in trees]
    blk = unary_union([main_r.buffer(2), allb.buffer(3), W.buffer(2), paths.buffer(.6)]); shapely.prepare(blk)

    def scatter(g, step, hh, kd, jit=.42, keep=1.0):
        x0, y0, x1, y1 = g.bounds
        gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
        q = np.column_stack([gx.ravel(), gy.ravel()])+rng.uniform(-jit, jit, (gx.size, 2))*step
        m = shapely.contains_xy(g, q[:, 0], q[:, 1]) & ~shapely.contains_xy(blk, q[:, 0], q[:, 1]) & (rng.uniform(size=len(q)) < keep)
        pts.extend((x, y, hh*s, kd) for (x, y), s in zip(q[m], rng.uniform(.7, 1.25, m.sum())))

    parks = {e['id']: area_of(e) for e in els if e.get('tags', {}).get('leisure') == 'park' and area_of(e) is not None}
    for q in polys(wd):
        cen = np.hypot(q.centroid.x, q.centroid.y) < 900
        if q.area < 2.5e4: scatter(q, 8.5 if cen else 12, 13, 'd')
        else: scatter(q, 15 if cen else 27, 13, 'd' if cen else 'c')
    for i, q in parks.items():
        q = q.difference(wd)
        if i == 632837016:                             # Комсомольский сквер: север - сплошная роща, юг - газон у церквей и ряды по краю
            scatter(q.intersection(box(X0, 88, X1, Y1)), 7, 14, 'd')
            scatter(q.difference(q.buffer(-13)).intersection(box(X0, Y0, X1, 88)), 8, 13, 'd', .3)
        elif i == 978829722:                           # площадь Ленина: рощи уже в OSM, остальное газон
            pass
        else:
            scatter(q, 14, 11, 'd')
    pts += [(-290+7*i, 106-4.5*i+3*(i % 2), 15+2*(i % 3), 'c') for i in range(8)]                 # ели вдоль проспекта у Успенского собора
    pts += [(112+6*i, -398+5*i, 12+(i % 3), 'c') for i in range(7)]                                 # ели у Николы Гостунского
    n_seen = len(pts)
    resid = unary_union([area_of(e) for e in els if e.get('tags', {}).get('landuse') == 'residential' and area_of(e) is not None]).difference(unary_union([wd, gr])).intersection(PLATE)
    for q in polys(resid):
        scatter(q, 21, 6.5, 'd', .5, .72)
    T = Mesh()
    ang = np.arange(5)*2*np.pi/5
    for x, y, h, k in pts:
        con = k == 'c'; r = h*(.2 if con else .3); zz = h*(.14 if con else .5)
        c = np.column_stack([x+r*np.cos(ang+x), y+r*np.sin(ang+x), np.full(5, zz)])
        col = shade(rgb('#5d7f58' if con else '#86a35f'), .88+.24*((x*13+y*7) % 1))
        tr = [(c[i], c[(i+1) % 5], (x, y, h)) for i in range(5)]
        if not con:
            tr += [(c[(i+1) % 5], c[i], (x, y, h*.14)) for i in range(5)]
        T.tris(tr, col)
    print('зданий %d, этажность из OSM %d, деревьев %d, из них дворовых условных %d' % (len(info), known, len(pts), len(pts)-n_seen))

    os.makedirs(os.path.join(A.out, 'model'), exist_ok=True)
    parts = dict(buildings=B, ground=G, trees=T)
    write_glb(os.path.join(A.out, 'model', 'ustyug_city.glb'), parts)
    write_glb(os.path.join(A.out, 'model', 'ustyug_center.glb'), {k: crop(m, 750) for k, m in parts.items()})
    stats = dict(buildings=len(info), floors_osm=known, churches=sum(r['s'] in ('church', 'obsc') for r in info), churches_seen=sum(r['s'] == 'obsc' for r in info),
                 houses_seen=sum(r['s'] == 'obs' for r in info), roofs_seen=sum('r' in r for r in info),
                 floors_est=sum(r['s'] == 'est' for r in info), rule_exact=[hit, tot], rule_near=[near, tot],
                 trees=len(pts), trees_yard=len(pts)-n_seen, osm_time=data['osm3s']['timestamp_osm_base'])
    json.dump(stats, open(os.path.join(A.out, 'model', 'stats.json'), 'w'), ensure_ascii=False, indent=1)
    write_viewer(A.out, parts, info, stats, slots, own)
    print(stats)


def crop(m, r):
    """Квадрат r вокруг центра: здания и деревья целиком, крупные треугольники земли режутся по границе."""
    p, _, c, b = m.arrays(); k = Mesh()
    if not len(p):
        return k
    t = p.reshape(-1, 3, 3); lo, hi = t[:, :, :2].min(1), t[:, :, :2].max(1); cen = t.mean(1)
    big = (hi-lo).max(1) > 60
    keep = ~big & (np.abs(cen[:, 0]) < r) & (np.abs(cen[:, 1]) < r)
    v = np.repeat(keep, 3); k.p, k.c, k.b = [p[v]], [c[v]], [b[v]]
    for i in np.flatnonzero(big & (lo < r).all(1) & (hi > -r).all(1)):
        q = [np.array(x) for x in t[i]]
        for ax in (0, 1):
            for s in (1, -1):
                out = []
                for u, w in zip(q, q[1:]+q[:1]):
                    du, dw = r-s*u[ax], r-s*w[ax]
                    if du >= 0: out.append(u)
                    if (du >= 0) != (dw >= 0): out.append(u+(w-u)*du/(du-dw))
                q = out
                if not q: break
            if not q: break
        if len(q) > 2:
            T = np.array([[q[0], q[j], q[j+1]] for j in range(1, len(q)-1)]); k.tris(T, c[i*3], b[i*3])
    k.n = [np.zeros_like(x) for x in k.p]
    return k


def lin(c):
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


def write_glb(path, parts):
    """glTF 2.0: Y вверх, метры, цвета вершин. Открывается в Blender, Unity, Windows 3D."""
    buf = bytearray(); views, accs, meshes, nodes = [], [], [], []
    def add(a, target, typ, ct, mm=False):
        while len(buf) % 4: buf.append(0)
        o = len(buf); buf.extend(a.tobytes()); views.append(dict(buffer=0, byteOffset=o, byteLength=a.nbytes, target=target))
        d = dict(bufferView=len(views)-1, componentType=ct, count=len(a), type=typ)
        if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        if ct == 5121: d['normalized'] = True
        accs.append(d); return len(accs)-1
    for name, m in parts.items():
        p, _, c, _ = m.arrays()
        if not len(p): continue
        P = np.column_stack([p[:, 0], p[:, 2], -p[:, 1]]).astype('<f4')                      # без нормалей: по стандарту glTF тогда плоские грани
        C = np.column_stack([np.round(lin(c)*255), np.full(len(c), 255)]).astype('u1')
        att = dict(POSITION=add(P, 34962, 'VEC3', 5126, True), COLOR_0=add(C, 34962, 'VEC4', 5121))
        meshes.append(dict(name=name, primitives=[dict(attributes=att, material=0)])); nodes.append(dict(name=name, mesh=len(meshes)-1))
    js = dict(asset=dict(version='2.0', generator='build_city.py', copyright='(c) OpenStreetMap contributors, ODbL 1.0'), scene=0,
              scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=accs, bufferViews=views,
              buffers=[dict(byteLength=len(buf))], materials=[dict(name='clay', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.95))])
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); buf += b'\0'*(-len(buf) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(buf))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(buf), 0x004E4942)+buf)


def write_viewer(out, parts, info, stats, slots, own):
    """Один HTML без сети: сжатые массивы + three.js внутри."""
    blobs, meta = [], {}
    for name, m in parts.items():
        p, n, c, b = m.arrays(); sc = 8                                                    # 12.5 см
        if name == 'buildings':                                                           # 3 см, координаты от центра плитки
            sc = 32; cen = p.reshape(-1, 3, 3).mean(1)[:, :2]; tile = np.round(cen/1400).astype(int)
            o = np.lexsort((tile[:, 0], tile[:, 1])); vo = (o[:, None]*3+np.arange(3)).ravel(); p, c, b = p[vo], c[vo], b[vo]; tl = tile[o]
            cut = np.flatnonzero(np.any(np.diff(tl, axis=0), axis=1))+1; st = np.r_[0, cut]; en = np.r_[cut, len(tl)]
            meta['tiles'] = [[int(k)*3, int(tl[i][0])*1400, int(tl[i][1])*1400] for i, k in zip(st, en)]
            p = p-np.column_stack([np.repeat(tl*1400, 3, 0), np.zeros(len(p))])
        P = np.round(np.column_stack([p[:, 0], p[:, 2], -p[:, 1]])*sc).astype('<i2')
        C = np.round(c*255).astype('u1')
        arr = [('p', P), ('c', C)]
        if name == 'buildings': arr.append(('b', b.astype('<u2')))
        for k, a in arr:
            raw = a.T.copy() if a.ndim > 1 else a
            meta[name+'.'+k] = dict(off=sum(map(len, blobs)), n=len(a)); blobs.append(raw.tobytes())
    z = gzip.compress(b''.join(blobs), 9, mtime=0)
    js = open(os.path.join(HERE, 'viewer.bundle.js'), encoding='utf8').read().replace('</script', '<\\/script')
    html = open(os.path.join(HERE, 'viewer.template.html'), encoding='utf8').read()
    houses = {k: dict(slots[k], glb=base64.b64encode(open(own[k], 'rb').read()).decode()) for k in slots}
    pay = dict(meta=meta, info=info, stats=stats, houses=houses)
    html = html.replace('/*PAYLOAD*/', 'window.CITY='+json.dumps(pay, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')+';window.CITYBIN="'+base64.b64encode(z).decode()+'";')
    html = html.replace('/*BUNDLE*/', js)
    open(os.path.join(out, 'viewer.html'), 'w', encoding='utf8').write(html)
    print('viewer.html %.1f МБ' % (len(html.encode())/1e6))


if __name__ == '__main__':
    main()
