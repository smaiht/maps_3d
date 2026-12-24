# номера домов улицы -> id: num.py "Шильниковского" [от до]; + в конце = уже записан
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, re
S=json.load(open(_ROOT+'/game/data/survey.json')); d=json.load(open(_ROOT+'/work/ustyug.json')); L=[]
for e in d['elements']:
    t=e.get('tags') or {}
    if 'building' in t and sys.argv[1].lower() in t.get('addr:street','').lower(): n=t.get('addr:housenumber','?'); L.append((int(re.match(r'\d+',n)[0]) if re.match(r'\d+',n) else 0,n,e['id']))
a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,999)
print(' '.join(f"{n}={i}{'+' if str(i) in S else ''}" for k,n,i in sorted(L) if a<=k<=b))
