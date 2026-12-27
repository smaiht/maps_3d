"""Дом сверен с панорамой: свой кадр поставлен рядом с панорамой с той же точки и рассмотрен крупно.
  sveren.py ID "lon,lat,азимут,наклон" "чего ещё не хватает, или пусто"   записать;   sveren.py   список
Обмерен не значит готов: готов только сверенный."""
import datetime, json, os, sys
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/svereno.json'); S = json.load(open(F, encoding='utf8')) if os.path.exists(F) else {}
if len(sys.argv) > 2: S[sys.argv[1]] = dict(v=sys.argv[2], d=str(datetime.date.today()), net=sys.argv[3] if len(sys.argv) > 3 else ''); json.dump(S, open(F, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
else: [print(k, q['d'], q['v'], q['net'] or 'совпадает') for k, q in S.items()]
print('сверено домов', len(S))
