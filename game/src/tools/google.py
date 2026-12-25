"""Google для сравнения с Яндексом: google.py "lon,lat,азимут,наклон[,угол]" ИМЯ   Просмотр улиц, лето 06.2019
                                     google.py "lon,lat[,метров]" ИМЯ             спутник; метров по высоте окна: 61, 121 (обычно) или 242
Пишет work/gog_ИМЯ.js (переход в той же вкладке) и work/goo_ИМЯ.js (выполнить следом): ждёт загрузку, прячет кнопки, возвращает
готовую строку 'точка google:...' для fas. Картинка здесь во всё окно: 2000 x 991, а не 705, поэтому впереди слово google:.
Угол здесь по ширине картинки, 41..127; в отличие от Яндекса открывается сразу по адресу. Открывается ближайшая точка съёмки, на перекрёстке может быть с другой улицы: смотреть вернувшиеся координаты."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import math, sys
JS = r"""async () => { const zz=t=>new Promise(r=>setTimeout(r,t)); for(let i=0;i<60&&!(document.readyState=='complete'&&/@[\d.]+,/.test(location.href)&&document.querySelector('canvas'));i++) await zz(250);
const st=document.getElementById('nasha_g')||document.createElement('style'); st.id='nasha_g'; st.textContent='body *{visibility:hidden!important} canvas{visibility:visible!important}'; await zz(%d); const txt=document.body.textContent||''; document.head.append(st); await zz(300);
const m=location.href.match(/@([\d.]+),([\d.]+),(?:[\d.]+a,)?(?:([\d.]+)y,)?(?:([\d.]+)h,)?(?:([\d.]+)t)?/); if(!/!1e1/.test(location.href)) return 'сверху google '+m[2]+','+m[1]+', '+((location.href.match(/,([\d.]+)m/)||[])[1])+' м по высоте окна';
const y=+m[3], hf=2*Math.atan(Math.tan(y*Math.PI/360)*innerWidth/innerHeight)*180/Math.PI, M={'янв':1,'февр':2,'мар':3,'апр':4,'ма':5,'июн':6,'июл':7,'авг':8,'сент':9,'окт':10,'нояб':11,'дек':12}, d=(txt.match(/Дата съемки:\s*([а-я]+)\.?\s*(\d{4})/)||[]), k=Object.keys(M).find(q=>(d[1]||'').startsWith(q));
return `точка google:${m[2]},${m[1]},${+(+(m[4]||0)).toFixed(2)},${+(m[5]-90).toFixed(2)},${hf.toFixed(1)} снято=${d[2]||'?'}-${String(M[k]||'?').padStart(2,'0')}` }"""
def main(a):
    v = [float(q) for q in a[0].split(',')]; n = '_'+a[1] if len(a) > 1 else ''
    if len(v) < 4: u = f'https://www.google.com/maps/@{v[1]},{v[0]},{int(v[2]) if len(v) > 2 else 121}m/data=!3m1!1e3?hl=ru'
    else: hf = v[4] if len(v) > 4 else 114.; y = math.degrees(2*math.atan(math.tan(math.radians(hf/2))*831/1677)); u = f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={v[1]},{v[0]}&heading={v[2]:g}&pitch={v[3]:g}&fov={y:.0f}&hl=ru'
    open(_ROOT+f'/work/gog{n}.js', 'w', encoding='utf8').write(f"() => {{ location.href='{u}'; return 1 }}"); open(_ROOT+f'/work/goo{n}.js', 'w', encoding='utf8').write(JS % (3500 if len(v) >= 4 else 3000)); print(u); print(f'work/gog{n}.js, потом work/goo{n}.js')
if __name__ == '__main__': main(sys.argv[1:])
