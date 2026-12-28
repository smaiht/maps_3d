#!/bin/bash
# Кусок города вокруг точки и кадры с тех же мест, что решил bun.py (x,y камеры в метрах), без пересчёта домов:
#   game/src/tools/kadr.sh x,y,РАДИУС ИМЯ "a:x,y,+2.5,азимут,наклон,угол" ...   -> out/ИМЯ_a.jpg   BEZ=деревья W=960 HH=480 SPP=10
# Кадр с приближением панорамы: один щелчок «+» сужает угол 98.2 до 70.4, два до 46.7, три до 29.5.
R="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$R/work/g"; P=../../.venv/bin/python; A=$1; N=$2; shift 2
$P ../../game/src/blend.py w ../tx ../trees3 ../../out/k_$N.blend --osm ../ustyug.json --around $A > scene_$N.log 2>&1 || { tail -5 scene_$N.log; exit 1; }
$P ../../game/src/shot.py ../../out/k_$N.blend ../../out/$N ${W:-960} ${HH:-480} ${SPP:-10} "$@" 2>&1 | grep -E "rror|^[a-z0-9]+ [0-9.]+ с"; rm -f ../../out/k_$N.blend
