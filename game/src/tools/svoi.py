"""svoi.py ID,ID,... "начало ключа точки;начало ключа точки"   после fas большого файла улицы вернуть всё чужое из прошлого коммита.
Пересчёт krasnoarmeyskaya.txt и sovetsky.txt чуть сдвигает давно сверенные дома (камера решается заново). Скрипт оставляет в json только названные дома и точки.
Ключи точек как в ground.json: 46.294882,60.762105 или сверху 46.2952. Порядок: ./u fas файл, затем .venv/bin/python game/src/tools/svoi.py ..."""
# оставить в json обмера только намеренные правки: чужие дома берутся из прошлого коммита
import json,subprocess as sp,sys
import os; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))+'/'; T=set(sys.argv[1].split(',')); V=sys.argv[2].split(';') if len(sys.argv)>2 else []
for f in ('facades','survey','outlines','ground','views','parts','zemlya'):
    p=f'game/data/{f}.json'; old=json.loads(sp.run(['git','show','HEAD:'+p],cwd=R,capture_output=True,text=True).stdout); s=open(R+p,encoding='utf8').read(); new=json.loads(s)
    if old==new: continue
    if not isinstance(new,dict): print(f,'не словарь'); continue
    n=0
    for k in list(new):
        if k in old and old[k]!=new[k] and k.split('/')[0] not in T and not any(k.startswith(v) for v in V): new[k]=old[k]; n+=1
    lost=[k for k in old if k not in new]; add=[k for k in new if k not in old]
    new={**{k:new[k] for k in old if k in new},**{k:new[k] for k in add}}
    json.dump(new,open(R+p,'w',encoding='utf8'),ensure_ascii=False,indent=0); print(f,'возвращено',n,'новых',add[:6],'убрано',lost[:6])
