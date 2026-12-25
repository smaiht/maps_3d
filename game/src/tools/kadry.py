"""Пачка видов сразу в нескольких вкладках, с номерами домов поверх панорамы.
  kadry.py улица "улица Луначарского" lu [все] [n=6]   сама расставляет точки вдоль улицы: каждая смотрит на 1-3 дома. Без «все» только те, что не обмерены
  kadry.py lu "lon,lat,аз,накл[,угол]" ...             свои точки
  kadry.py lu "lon,lat,аз,накл" air                    шар
На каждый вид два файла: work/k_ИМЯ.js и work/z_ИМЯ.js (ИМЯ = lu1, lu2 ...).
  k_ первый раз переходит по адресу и сразу возвращается (вкладки грузятся одновременно), второй раз ставит самый свежий год, рисует края и номера домов
     и возвращает строку 'точка ...' и заготовку '@ID E.. L.. H..' по модели: сверить с кадром, поправить числа, дописать окна.
  z_ на той же странице переключает на зиму 2020 (или год из z=2012) и делает то же.
Порядок: k_1..k_4 в четырёх вкладках одним сообщением, потом k_1 + снимок, k_2 + снимок ... Снимки jpeg, окно emulate 1677x831x1.1926: 0,6 с на снимок вместо 11."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import json, math, sys, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src', _ROOT+'/game/src/tools']
KX, KY = 54514.63, 111425.064
ll = lambda p: (p[0]/KX+46.3034, p[1]/KY+60.7603)
JS = r"""async () => { const NM=%(name)s, URL_=%(url)s, YEAR=%(year)s, SPAN=%(span)s, STAY=%(stay)s, B=%(houses)s, G=%(grid)s, HC=%(hc)s;
const zz=t=>new Promise(r=>setTimeout(r,t)), UH=()=>decodeURIComponent(location.href), g=k=>(UH().match(new RegExp('panorama\\['+k+'\\]=([-\\d.,_]+)'))||[])[1]||'';
if(!STAY && window.__go){ await zz(9000); return 'ещё грузится, повторить' }
if(!STAY && sessionStorage.nasha!==NM){ sessionStorage.nasha=NM; window.__go=NM; setTimeout(()=>{location.href=URL_},150); return 'поехали '+NM }
for(let i=0;i<80&&!(/panorama/.test(location.href)&&document.querySelector('canvas'));i++) await zz(150);
const st=document.getElementById('nasha_p')||document.createElement('style'); st.id='nasha_p'; st.textContent='.panorama-controls-view__arrows,[class*="panorama"] [class*="arrow"],[class*="panorama-marker"],[class*="panorama"] [class*="placemark"],[class*="panorama"] [class*="toponym"]{opacity:0!important}'; document.head.append(st);
const hb=()=>[...document.querySelectorAll('.panorama-controls-view__history button, button')].find(e=>/^20\d\d$/.test(e.innerText.trim())); let years=[];
for(let i=0;i<30&&!hb();i++) await zz(150);
if(hb()){ hb().click(); for(let i=0;i<12&&!document.querySelector('.panorama-history-control__item');i++) await zz(100); const L=[...document.querySelectorAll('.panorama-history-control__item')]; years=L.map(e=>e.innerText.trim()); const Y=YEAR||years.slice().sort().pop(), t=L.find(e=>e.innerText.trim()==Y);
 if(t&&!t.className.includes('_selected')){ const u0=UH(); t.click(); for(let i=0;i<20&&UH()==u0;i++) await zz(150); await zz(500) } else if(L.length){ (L.find(e=>e.className.includes('_selected'))||L[0]).click(); await zz(200) } }
const span=()=>+g('span').split(',')[0], cx=innerWidth/2, cy=innerHeight*705/991/2; let c=document.elementFromPoint(cx,cy); if(!c||c.tagName!='CANVAS') c=[...document.querySelectorAll('canvas')].sort((a,b)=>b.clientWidth*b.clientHeight-a.clientWidth*a.clientHeight)[0];
for(let i=0,same=0;i<16&&span()>SPAN+1.5&&same<3;i++){ const l=span(); c.dispatchEvent(new WheelEvent('wheel',{deltaY:l-SPAN>25?-240:-90,clientX:cx,clientY:cy,bubbles:true,cancelable:true,view:window})); for(let j=0;j<6&&span()==l;j++) await zz(120); same=span()==l?same+1:0 }
await zz(1100);
const [lon,lat]=g('point').split(',').map(Number), [az,pt]=g('direction').split(',').map(Number), sp=span(), RD=Math.PI/180, C=[(lon-46.3034)*%(kx)s,(lat-60.7603)*%(ky)s];
const gz=(x,y)=>{ const i=Math.max(0,Math.min(G.n-1,Math.round((y-G.y)/G.s))), j=Math.max(0,Math.min(G.n-1,Math.round((x-G.x)/G.s))); return G.z[i*G.n+j]/100 };
const Cz=gz(...C)+HC, f=1000/Math.tan(sp/2*RD), A=az*RD, P=pt*RD, F=[Math.sin(A)*Math.cos(P),Math.cos(A)*Math.cos(P),Math.sin(P)], R=[Math.cos(A),-Math.sin(A),0], U=[R[1]*F[2]-R[2]*F[1],R[2]*F[0]-R[0]*F[2],R[0]*F[1]-R[1]*F[0]];
const pr=(x,y,z)=>{ const v=[x-C[0],y-C[1],z-Cz], d=v[0]*F[0]+v[1]*F[1]+v[2]*F[2]; return d>.5?[1000+f*(v[0]*R[0]+v[1]*R[1])/d, 352.5-f*(v[0]*U[0]+v[1]*U[1]+v[2]*U[2])/d]:null };
const cut=(a,b,p,q)=>{ const s=(o,m,n)=>(m[0]-o[0])*(n[1]-o[1])-(m[1]-o[1])*(n[0]-o[0]); return s(a,b,p)*s(a,b,q)<0&&s(p,q,a)*s(p,q,b)<0 };
const hid=(m,id)=>B.some(b=>b.i!=id&&b.p.some((p,k)=>cut(C,m,p,b.p[(k+1)%%b.p.length])));
document.getElementById('nasha')?.remove(); const N='http://www.w3.org/2000/svg', S=document.createElementNS(N,'svg'); S.id='nasha'; S.setAttribute('viewBox','0 0 2000 705'); S.style.cssText=`position:fixed;left:0;top:0;width:${innerWidth}px;height:${innerWidth*705/2000}px;pointer-events:none;z-index:9999`;
const mk=(t,a,x)=>{const e=document.createElementNS(N,t); for(const k in a) e.setAttribute(k,a[k]); if(x) e.textContent=x; S.append(e)}; const out=[];
for(const b of B){ const W=[]; b.p.forEach((p,k)=>{ const q=b.p[(k+1)%%b.p.length], L=Math.hypot(q[0]-p[0],q[1]-p[1]); if(L<1.5) return; const n=[(q[1]-p[1])/L,-(q[0]-p[0])/L], m=[(p[0]+q[0])/2,(p[1]+q[1])/2]; if((m[0]-C[0])*n[0]+(m[1]-C[1])*n[1]>=0) return;
  const T=[]; for(let s=0;s<=40;s++){ const x=p[0]+(q[0]-p[0])*s/40,y=p[1]+(q[1]-p[1])*s/40,z=gz(x+n[0]*.6,y+n[1]*.6), a=pr(x,y,z), h=pr(x,y,b.z+b.h); if(a&&h&&a[0]>-30&&a[0]<2030) T.push([a[0],a[1],h[1],s,x,y]) } if(T.length<3) return; T.sort((a,b)=>a[0]-b[0]);
  const w=T[T.length-1][0]-T[0][0]; if(w<35) return; const v=[.25,.5,.75].filter(t=>{const e=T[Math.floor(T.length*t)]; return !hid([e[4]+n[0]*.3,e[5]+n[1]*.3],b.i)}).length; if(!v) return;
  const e0=T[0], e1=T[T.length-1], whole0=e0[3]==0||e0[3]==40, whole1=e1[3]==0||e1[3]==40, M=T[T.length>>1]; W.push({w,n:Math.round((Math.atan2(n[0],n[1])/RD+360)%%360),x0:whole0?Math.round(e0[0]):'',x1:whole1?Math.round(e1[0]):'',M,e0,e1,d:Math.hypot(M[4]-C[0],M[5]-C[1]),v}) });
 W.sort((a,b)=>b.w-a.w); W.slice(0,2).forEach((o,k)=>{ const c=b.o?'#00e5ff':'#ffe000'; mk('polyline',{points:[[o.e0[0],o.e0[2]],[o.e0[0],o.e0[1]],[o.e1[0],o.e1[1]],[o.e1[0],o.e1[2]]].map(q=>q.map(Math.round).join()).join(' '),fill:'none',stroke:c,'stroke-width':1.5,'stroke-dasharray':'7 6',opacity:.85});
  if(!k) mk('text',{x:Math.max(60,Math.min(1940,o.M[0])),y:Math.min(o.M[1]+22,695),fill:c,stroke:'#000','stroke-width':4,'paint-order':'stroke','font-size':19,'text-anchor':'middle'},'№'+b.n+' '+b.i);
  out.push([o.d, k?1:0, b.i, (k?'      ':'')+`@${b.i}${k?'':' '+(b.n?'№'+b.n:'')+' '+b.t} ${Math.round(o.d)}м  E${o.x0},${o.x1}/${o.n} L${Math.round(o.M[0])},${Math.round(o.M[1])} H${Math.round(o.M[0])},${Math.round(o.M[2])}${o.v<3?' заслонён':''}`]) }) }
document.body.append(S); const near={}; out.forEach(o=>near[o[2]]=Math.min(near[o[2]]??1e9,o[0])); out.sort((a,b)=>near[a[2]]-near[b[2]]||a[2]-b[2]||a[1]-b[1]); const id=g('id'), dt=+(id.split('_').pop()||0), yb=hb()?.innerText.trim(), sn=dt?new Date(dt*1000).toISOString().slice(0,7):yb=='2025'?'2025-08':yb||'?', r=s=>+(+s).toFixed(2);
return [`точка ${g('point')},${r(az)},${r(pt)},${sp.toFixed(1)} снято=${sn}`, 'годы '+years.join(' ')+(dt?' день '+new Date(dt*1000).toISOString().slice(0,10):''), ...out.slice(0,14).map(o=>o[3])] }"""


def url(v, air=False):
    lon, lat, az, pt = v[:4]; q = lambda k, w: f'panorama%5B{k}%5D='+str(w).replace(',', '%2C')
    return f'https://yandex.ru/maps/10854/velikiy-ustug/?l=stv%2Csta&ll={lon:.6f}%2C{lat:.6f}&'+'&'.join(([q('air', 'true')] if air else [])+[q('direction', f'{az:g},{pt:g}'), q('full', 'true'), q('point', f'{lon:.6f},{lat:.6f}'), q('span', '117.2,60')])+'&z=17'


class City:
    def __init__(s):
        import bldg as BG, fas, pickle
        D = _ROOT+'/work/g/w/'; s.BG, s.fas, s.N = BG, fas, BG.net(D); s.Z = np.load(D+'relief.npy', mmap_mode='r'); s.PJ = fas.load(_ROOT+'/game/data/parts.json'); s.FJ = fas.load(fas.FA); s.SV = fas.load(_ROOT+'/game/data/survey.json'); s.K = {k: v['info'] for k, v in pickle.load(open(D+'houses.pkl', 'rb')).items()}; s.B = [b for b in s.N['B'] if b['g'].area > 12]; s.T = shapely.STRtree([b['g'] for b in s.B])
        s.done = {i.split('/')[0] for i, e in s.FJ.items() if e.get('o')}
    def grid(s, x, y, r=125, st=3):
        n = int(2*r/st)+1; x0, y0 = round(x-r), round(y-r); z = [int(round(float(s.Z[y0+i*st+3072, x0+j*st+3584])*100)) for i in range(n) for j in range(n)]; return dict(x=x0, y=y0, s=st, n=n, z=z)
    def around(s, x, y, r=110):
        O = []
        for j in s.T.query(Point(x, y).buffer(r)):
            b = s.B[j]; i = str(b['id']); parts = s.BG.split(b['g'], s.PJ[i]) if i in s.PJ else [b['g']]; e = s.SV.get(i, {}); k = s.K.get(b['id'], {}); fl = e.get('fl') or k.get('fl') or 1
            for m, g in enumerate(parts):
                n = f'{i}/{m+1}' if len(parts) > 1 else i; q = shapely.geometry.polygon.orient(s.fas.body_of(g, b.get('poly'))); h = s.FJ.get(n, {}).get('H') or float(fl)*2.9+.3; O.append(dict(i=n, n=b['t'].get('addr:housenumber', ''), z=round(float(b['z']), 2), h=round(float(h), 2), p=[[round(float(c), 1) for c in p] for p in q.exterior.coords[:-1]], o=int(i in s.done), t=('' if g.area > 45 else 'сарай ')+f"эт{fl}"+(' обмерен' if i in s.done else ' '+' '.join(str(e[q]) for q in ('mat', 'wall', 'roof') if q in e) if e else ' не осмотрен')))
        return O


def write(c, name, v, air=False, winter='2020'):
    x, y = (v[0]-46.3034)*KX, (v[1]-60.7603)*KY; a = dict(name=json.dumps(name), url=json.dumps(url(v, air)), span=v[4] if len(v) > 4 else 117.2, houses=json.dumps(c.around(x, y, 110 if not air else 420), ensure_ascii=False, separators=(',', ':')), grid=json.dumps(c.grid(x, y, *((125, 3) if not air else (450, 10))), separators=(',', ':')), hc=2.5 if not air else 125, kx=KX, ky=KY)
    for p, yr, stay in (('k', '', 'false'), ('z', winter, 'true')): open(f'{_ROOT}/work/{p}_{name}.js', 'w', encoding='utf8').write(JS % dict(a, year=json.dumps(yr), stay=stay))


def street(c, name, every=False):
    """Точки вдоль улицы: у каждой фасады 1-3 соседних домов одной стороны, глядим поперёк улицы."""
    A = [LineString(c.N['X'][w['i']]) for w in c.N['W'] if w['drive'] and w['name'] == name] or [LineString(c.N['X'][w['i']]) for w in c.N['W'] if w['drive']]; U = shapely.union_all(A); R = []
    ALL = [LineString(c.N['X'][w['i']]) for w in c.N['W'] if w['drive'] and w['k'] not in ('track',)]; TA = shapely.STRtree(ALL)
    for b in c.B:
        if b['t'].get('addr:street') != name or not every and str(b['id']) in c.done or b['g'].area < 25: continue
        g = c.fas.body_of(b['g'], b.get('poly')); m = g.centroid; ax = U if U.distance(m) < 60 else ALL[TA.nearest(m)]; q = ax.interpolate(ax.project(m)) if ax.geom_type == 'LineString' else shapely.ops.nearest_points(ax, m)[0]; d = np.array([m.x-q.x, m.y-q.y]); L = np.hypot(*d)
        if L < 1: continue
        n = d/L; t = np.array([n[1], -n[0]]); P = np.array(g.exterior.coords); near = float(((P-[q.x, q.y])@n).min()); R.append(dict(b=b, q=np.array([q.x, q.y]), n=n, t=t, d=max(near, 5), P=P, az=math.degrees(math.atan2(*n)) % 360))
    V = []; R.sort(key=lambda r: (round(r['az']/90) % 4, float(r['q']@[math.sin(math.radians(r['az']+90)), math.cos(math.radians(r['az']+90))])))
    for r in R:
        for v in V[-1:]:                                                                    # в прежний вид, если все фасады войдут в +-52 градуса или дома ближе 24 м: панорамы стоят через 25 м, чаще откроется та же самая
            G = v+[r]; q = np.mean([k['q'] for k in G], 0); n = np.mean([k['n'] for k in G], 0); n /= np.hypot(*n); t = np.array([n[1], -n[0]])
            if abs((r['az']-v[0]['az']+180) % 360-180) < 20 and len(G) < 4 and (max(np.hypot(*(k['q']-j['q'])) for k in G for j in G) < 24 or all(abs(math.degrees(math.atan2((p-q)@t, max((p-q)@n, 1)))) < 52 for k in G for p in k['P'] if (p-q)@n < k['d']+4)): v.append(r); break
        else: V.append([r])
    return [((*ll(np.mean([k['q'] for k in v], 0)), round(math.degrees(math.atan2(*np.mean([k['n'] for k in v], 0))) % 360), 3), v) for v in V]


def main(a):
    import shapely.ops
    c = City(); air = 'air' in a; a = [q for q in a if q != 'air']
    if a[0] == 'улица':
        every = 'все' in a; V = street(c, a[1], every); pre = a[2]
        for k, (v, H) in enumerate(V): write(c, f'{pre}{k+1}', v); print(f"{pre}{k+1}  {v[0]:.6f},{v[1]:.6f},{v[2]},{v[3]}  "+', '.join(f"№{h['b']['t'].get('addr:housenumber', '')} {h['b']['id']} ({h['d']:.0f}м)" for h in H))
        C = np.array([[h['b']['g'].centroid.x, h['b']['g'].centroid.y] for _, H in V for h in H]); T = []                      # снимки сверху: широкое окно 244 x 121 м
        while len(C):
            X, Y = np.meshgrid(np.arange(C[:, 0].min(), C[:, 0].max()+13, 12), np.arange(C[:, 1].min(), C[:, 1].max()+7, 6)); Q = np.stack([X.ravel(), Y.ravel()], 1); I = (abs(C[None, :, 0]-Q[:, None, 0]) < 108) & (abs(C[None, :, 1]-Q[:, None, 1]) < 48); n = I.sum(1); D = np.where(I, np.hypot(C[None, :, 0]-Q[:, None, 0], C[None, :, 1]-Q[:, None, 1]), 0).sum(1)/np.maximum(n, 1); k = np.lexsort((D, -n))[0]
            if n[k] == 0: Q, I, k = C[:1], np.arange(len(C))[None] == 0, 0
            T.append(ll(Q[k])); C = C[~I[k]]
        import over
        for k, p in enumerate(T): over.main([f'{p[0]:.6f},{p[1]:.6f},20', 'широко', f'{pre.upper()}{k+1}'])
        for k, p in enumerate(T): print(f'сверху {pre.upper()}{k+1}: точка сверху:{p[0]:.6f},{p[1]:.6f},19')
    else:
        pre = a[0]; j = 0
        for q in a[1:]: v = [float(t) for t in q.split(',')]; n = pre if len(a) == 2 else f'{pre}{j+1}'; j += 1; write(c, n, v, air); print(n, q)


if __name__ == '__main__': main(sys.argv[1:])
