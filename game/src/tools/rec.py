"""rec.py имя 'r:3 26 33;g:2 7 8;...' -> data/roofs.json"""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys,json,os
p=_ROOT+'/game/data/roofs.json'; D=json.load(open(p)) if os.path.exists(p) else {}; L=json.load(open(_ROOT+f'/work/g/pl_{sys.argv[1]}.json')); n=0; S=set()
for q in sys.argv[2].split(';'):
    c,v=q.strip().split(':')
    for a in v.split(): D[str(L[int(a)])]=c; n+=1; S.add(int(a))
json.dump(D,open(p,'w'),indent=0); print('записано',n,'всего',len(D),'пропущены',[i for i in range(len(L)) if i not in S])
