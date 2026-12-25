"""Наша модель поверх снимка Яндекса сверху: over.py lon,lat[,z=20] [сдвиг dx,dy] [имя] -> work/over[_имя].js и work/gotop[_имя].js (переход на этот снимок)
Файл выполнить на странице карты со слоем «спутник» (l=sat, тот же центр и масштаб, панель скрипт свернёт сам): поверх снимка лягут контуры домов
с номерами, деревья, заборы, площадки и столбы. Слово «широко»: окно emulate 3354x1662x0.5963, в кадре 244 x 121 м того же снимка z=20, для fas писать масштаб 19. Сдвиг в метрах: насколько снимок уехал от карты, его печатает fas для вида «сверху»."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, math, numpy as np, shapely
sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src', _ROOT+'/game/src/tools']
def scale(z): return 54514.63*360/(256*2**z)                                               # метров в точке экрана (css)
def main(a):
    import bldg as BG, fas, obs, pickle
    v = [float(q) for q in a[0].split(',')]; lon, lat = v[:2]; z = v[2] if len(v) > 2 else 20; wide = 'широко' in a; a = [q for q in a if q != 'широко']; dx, dy = map(float, a[1].split(',')) if len(a) > 1 and ',' in a[1] else fas.TOP; s = scale(z); w_ = 2 if wide else 1
    cx, cy = (lon-46.3034)*54514.63+dx, (lat-60.7603)*111425.064+dy; bx = shapely.box(cx-1000*s*w_, cy-520*s*w_, cx+1000*s*w_, cy+520*s*w_); D = _ROOT+'/work/g/w/'; N = BG.net(D); PJ = fas.load(_ROOT+'/game/data/parts.json'); FJ = fas.load(fas.FA); O = []
    P = lambda c: ' '.join(f'{(x-cx)/s:.1f},{(cy-y)/s:.1f}' for x, y in c)
    for b in N['B']:
        if not b['g'].intersects(bx): continue
        i = str(b['id']); parts = BG.split(b['g'], PJ[i]) if i in PJ else [b['g']]
        for k, g in enumerate(parts):
            n = f'{i}/{k+1}' if len(parts) > 1 else i; q = fas.body_of(g, b.get('poly')); c = q.centroid; O.append(['p', P(q.exterior.coords), '#00e5ff' if n in FJ else '#ffd400', n+' '+b['t'].get('addr:housenumber', ''), round((c.x-cx)/s), round((cy-c.y)/s)])
    Y = pickle.load(open(D+'yards.pkl', 'rb')); F = Y.get('F', [])
    for o in obs.fences([f for f in F if shapely.box(*np.array(f[0])[:, :2].min(0), *np.array(f[0])[:, :2].max(0)).intersects(bx)] if F else []):
        c = np.array(o[0])[:, :2]
        if bx.intersects(shapely.LineString(c)): O.append(['l', P(c), '#ff40ff' if len(o) > 3 else '#c08040'])
    for o in obs.J:
        if o['k'] == 'area' and bx.intersects(shapely.Polygon(o['p'])): O.append(['p', P(o['p']+o['p'][:1]), '#ffffff'])
        if o['k'] == 'shed':
            u, w = np.array([math.cos(o['a']), math.sin(o['a'])])*o['L']/2, np.array([-math.sin(o['a']), math.cos(o['a'])])*o['W']/2; m = np.array([o['x'], o['y']])
            if bx.contains(shapely.Point(m)): O.append(['p', P([m+u+w, m+u-w, m-u-w, m-u+w]), '#ff8000'])
        if o['k'] in ('tree', 'pole') and bx.contains(shapely.Point(o['p'])): O.append(['c', round((o['p'][0]-cx)/s), round((cy-o['p'][1])/s), '#ff3030' if o['k'] == 'tree' else '#ffffff', 5 if o['k'] == 'tree' else 3])
    T = np.load(D+'trees.npy'); T = T[obs.free(T)] if len(T) else T; T = T[(abs(T[:, 0]-cx) < 1000*s*w_) & (abs(T[:, 1]-cy) < 520*s*w_)]
    for t in T: O.append(['c', round((t[0]-cx)/s), round((cy-t[1])/s), '#60ff60', 3])
    js = """async () => { const zz=t=>new Promise(r=>setTimeout(r,t)); for(let i=0;i<40&&!(document.readyState=='complete'&&document.querySelector('.sidebar-toggle-button')&&document.querySelector('canvas,ymaps')&&/l=sat|sputnik/.test(location.href));i++) await zz(300); await zz(500); const t=document.querySelector('.sidebar-toggle-button'); if(t && !t.className.includes('_collapsed')){ t.click(); await new Promise(r=>setTimeout(r,1500)) }
let st=document.getElementById('nasha_st'); if(!st){ st=document.createElement('style'); st.id='nasha_st'; st.textContent='.sidebar-container,.map-controls,.search-form-view,[class*="map-controls"],[class*="app__"] [class*="controls"]{opacity:0!important}'; document.head.append(st) }
document.getElementById('nasha')?.remove(); const N='http://www.w3.org/2000/svg', S=document.createElementNS(N,'svg'); S.id='nasha'; S.style.cssText='position:fixed;left:0;top:0;width:100vw;height:100vh;pointer-events:none;z-index:9999';
const W=innerWidth/2,H=innerHeight/2,G=document.createElementNS(N,'g'); G.setAttribute('transform',`translate(${W},${H})`); S.append(G); const O=%s; const mk=(t,a,x)=>{const e=document.createElementNS(N,t); for(const k in a) e.setAttribute(k,a[k]); if(x) e.textContent=x; G.append(e)};
for(const o of O){ if(o[0]=='c') mk('circle',{cx:o[1],cy:o[2],r:o[4],fill:'none',stroke:o[3],'stroke-width':1.5}); else { mk(o[0]=='p'?'polygon':'polyline',{points:o[1],fill:'none',stroke:o[2],'stroke-width':innerWidth>2500?2.4:1.5}); if(o[3]) mk('text',{x:o[4],y:o[5],fill:'#fff',stroke:'#000','stroke-width':innerWidth>2500?5:3,'paint-order':'stroke','font-size':innerWidth>2500?21:11,'text-anchor':'middle'},o[3]) } }
document.body.append(S); await zz(1200); return O.length+' '+location.href.slice(-60) }""" % json.dumps(O, ensure_ascii=False)
    nm = [q for q in a[1:] if "," not in q]; fn = f'work/over{"_"+nm[0] if nm else ""}.js'; open(_ROOT+'/'+fn, 'w', encoding='utf8').write(js); open(_ROOT+'/work/gotop'+('_'+nm[0] if nm else '')+'.js', 'w').write(f"() => {{ location.href='https://yandex.ru/maps/10854/velikiy-ustug/?l=sat&ll={lon},{lat}&z={z:.0f}'; return 1 }}"); print(f'{fn}: предметов {len(O)}, {s:.4f} м в точке, центр {cx:.1f},{cy:.1f}')
if __name__ == '__main__': main(sys.argv[1:])
