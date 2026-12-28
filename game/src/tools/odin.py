"""Быстро пересчитать один-два дома из v3/src/houses5.py и вставить в detail.pkl, 10 секунд вместо 35:  .venv/bin/python game/src/tools/odin.py b78 b17   После правок в разных домах перед коммитом всё равно полный detail.py."""
import sys,os,re
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); os.chdir(R+'/work/g'); src=open(R+'/game/src/detail.py').read(); names=sys.argv[1:]
src=re.sub(r"for fn in \(.*?\):", "for fn in ("+''.join(f'H5.{n}, ' for n in names)+"):", src, count=1); i=src.index("    k = Kit(); near = dict(ST.NEAR)"); src=src[:i]+"    old = pickle.load(open(d+'/detail.pkl', 'rb')); old.update(out); [old.pop(fn, None) for fn in ()]; pickle.dump(old, open(d+'/detail.pkl', 'wb')); print({k: v['name'] for k, v in out.items()})\n\n\nmain()\n"
src=src.replace("HERE = os.path.dirname(os.path.abspath(__file__))","HERE = '"+R+"/game/src'"); sys.argv=['detail.py','../ustyug.json','w']; exec(compile(src,'detail1','exec'))
