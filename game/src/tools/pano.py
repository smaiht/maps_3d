"""Навести панораму Яндекса в браузере: pano.py "lon,lat,азимут,наклон[,угол]" [год|зима|НОМЕР] [air] [имя]
Печатает адрес, пишет work/go[_имя].js (выполнить первым: переход по адресу в той же вкладке) и work/pano[_имя].js: выполнить на открывшейся странице. Скрипт выбирает год, приближает колёсиком до угла
(117 самый широкий, 41 самый крупный; по адресу угол не открывается), прячет стрелки и метки и возвращает готовую строку 'точка ...' для fas,
номер панорамы, дату съёмки (последнее число номера это время съёмки) и какие ещё годы есть у этой точки."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import json, re, sys
JS = r"""async () => { const Y=%s, SPAN=%s, zz=t=>new Promise(r=>setTimeout(r,t)), U=()=>decodeURIComponent(location.href), g=k=>(U().match(new RegExp('panorama\\['+k+'\\]=([-\\d.,_]+)'))||[])[1]||'';
const date=i=>{const n=+(i.split('_').pop()||0); return n?new Date(n*1000).toISOString().slice(0,10):'?'};
const st=document.getElementById('nasha_p')||document.createElement('style'); st.id='nasha_p'; st.textContent='.panorama-controls-view__arrows,[class*="panorama"] [class*="arrow"],[class*="panorama-marker"],[class*="panorama"] [class*="placemark"],[class*="panorama"] [class*="toponym"]{opacity:0!important}'; document.head.append(st);
for(let i=0;i<40&&!(document.readyState=='complete'&&/panorama/.test(location.href)&&document.querySelector('canvas'));i++) await zz(250);
let years=[]; const hb=()=>[...document.querySelectorAll('.panorama-controls-view__history button, button')].find(e=>/^20\d\d$/.test(e.innerText.trim()));
for(let i=0;i<20&&!hb();i++) await zz(300);
if(hb()){ hb().click(); await zz(700); let L=[...document.querySelectorAll('.panorama-history-control__item')]; years=L.map(e=>e.innerText.trim()); const t=Y&&L.find(e=>e.innerText.trim()==Y); if(t&&!t.className.includes('_selected')){ const u0=U(); t.click(); for(let i=0;i<20&&U()==u0;i++) await zz(250); await zz(900) } else if(L.length){ (L.find(e=>e.className.includes('_selected'))||L[0]).click(); await zz(600) } }
const span=()=>+g('span').split(',')[0], x=innerWidth/2, y=innerHeight*705/991/2; let c=document.elementFromPoint(x,y); if(!c||c.tagName!='CANVAS') c=[...document.querySelectorAll('canvas')].sort((a,b)=>b.clientWidth*b.clientHeight-a.clientWidth*a.clientHeight)[0];
let last=0; for(let i=0;i<14&&span()>SPAN+1.5;i++){ c.dispatchEvent(new WheelEvent('wheel',{deltaY:span()-SPAN>25?-240:-90,clientX:x,clientY:y,bubbles:true,cancelable:true,view:window})); await zz(650); if(i>3&&span()==last) break; last=span() }
await zz(1200); const f=s=>s.split(',').map(q=>+(+q).toFixed(3)).join(','), id=g('id'), yb=hb()?.innerText.trim(); return `точка ${g('point')},${f(g('direction'))},${span().toFixed(1)} снято=${id?date(id).slice(0,7):yb=='2025'?'2025-08':yb}   | номер ${id} от ${date(id)}, на кнопке ${hb()?.innerText.trim()}, годы: ${years.join(' ')}` }"""
def main(a):
    v = a[0].split(','); lon, lat, az, pt = v[:4]; sp = float(v[4]) if len(v) > 4 else 117.2; year = pid = ''; air = 'air' in a[1:]; name = ''
    for q in a[1:]:
        if q == 'зима': year = '2020'
        elif re.fullmatch(r'20\d\d', q): year = q
        elif q.count('_') >= 3: pid = q
        elif q != 'air': name = q
    p = '%5B{}%5D={}'; q = lambda k, w: 'panorama'+p.format(k, str(w).replace(',', '%2C')); fn = 'work/pano'+('_'+name if name else '')+'.js'
    open(_os.path.join(_ROOT, fn), 'w', encoding='utf8').write(JS % (json.dumps(year), sp))
    u = ('https://yandex.ru/maps/10854/velikiy-ustug/?l=stv%2Csta&ll='+f'{lon}%2C{lat}&'+'&'.join(([q('air', 'true')] if air else [])+[q('direction', f'{az},{pt}'), q('full', 'true')]+([q('id', pid)] if pid else [])+[q('point', f'{lon},{lat}'), q('span', '117.2,60')])+'&z=17'); print(u); print(fn); open(_os.path.join(_ROOT, 'work/go'+('_'+name if name else '')+'.js'), 'w').write(f"() => {{ location.href='{u}'; return 1 }}")
if __name__ == '__main__': main(sys.argv[1:])
