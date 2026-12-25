"""Записать увиденное в панораме: sv.py 'улица|номер|fl|mat|wall|roof[|ключ=знач,...]' ...   или id:число вместо улица|номер. mat: b доски l бревно s сайдинг p штукатурка k кирпич
ключи: plus=3+4 показать эти части дома вдобавок к старой подробной модели проспекта, n окон по фасаду, cc цвет наличника, frame цвет рам, pl цоколь, case none|wood|trim, shape gable|hip|flat|gambrel (ломаная мансарда)|mono (односкатная: pitch уклон, ga азимут, куда падает скат), gd=1 фронтон на улицу, gd=0 конёк вдоль улицы, ga=48 фронтон глядит на азимут 48 (для угловых домов), rot=1 конёк поперёк, pitch, mez=1 мезонин, por=0..1 крыльцо-сени с улицы, dr=0..1 дверь с улицы, fh высота этажа, ph видимая высота цоколя над землёй (.1 у витрин), cw ширина обрамления окна, kar=0 без белого карниза и пояса, w1 m1 h1 цвет, материал и высота верха первого этажа, если низ другой (фронтон другого цвета: wall цвет фронтона, w1 цвет стен, h1 высота карниза); lf=1 низ другой только с улицы, sw sm цвет и материал боков, av ширина белой обводки окон с аркой, ov вынос крыши; крыша может быть цветом #74594c, ww wh окно, kind house|town|block|shed|garage|ind|big"""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys,json,os; sys.path.insert(0,_ROOT+'/work/g'); import who
p=_ROOT+'/game/data/survey.json'; D=json.load(open(p)) if os.path.exists(p) else {}; M=dict(b='boards',l='logs',s='siding',p='plaster',k='brick',n='panel',f='prof'); bad=[]
A={}
for i,g,t,k,z in who.N: A.setdefault((t.get('addr:housenumber','').upper().replace(' ','')),[]).append((t.get('addr:street','').lower(),i))
for a in sys.argv[1:]:
    q=a.split('|')
    if q[0][:3]=='id:': i=q[0][3:]; q=[0]+q
    else:
        c=[i for s,i in A.get(q[1].upper(),[]) if q[0].lower() in s]
        if len(c)!=1: bad.append((a,c)); continue
        i=c[0]
    e=D.setdefault(str(i),{})
    if q[2]: e['fl']=float(q[2]) if '.' in q[2] else int(q[2])
    if len(q)>3 and q[3]: e['mat']=M[q[3]]
    if len(q)>4 and q[4]: e['wall']='#'+q[4]
    if len(q)>5 and q[5]:
        assert q[5] in 'g s k d r n b o w v t f'.split() or q[5].startswith('#'), 'нет такого кода крыши: '+q[5]
        e['roof']=q[5]
    if len(q)>6:
        for kv in q[6].split(','):
            if '=' not in kv: continue
            k,v=kv.split('='); e[k]='#'+v if k in ('cc','c1','frame','pl','low','dc','w1','sw','wall') else M[v] if k in ('m1','sm') else v
json.dump(D,open(p,'w'),ensure_ascii=False,indent=0); print('домов в списке',len(D),'не нашёл:',bad)
