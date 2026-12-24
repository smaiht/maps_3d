#!/bin/bash
# Подготовить папку к работе: Python с Blender (bpy), текстуры, деревья, карта, рельеф.  bash setup.sh
# Повторный запуск безопасен: уже сделанное пропускается.
set -e
cd "$(dirname "$0")"; ROOT="$(pwd)"; D="$ROOT/game/data"; W="$ROOT/work"; PY="$ROOT/.venv/bin/python"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) V=$(sw_vers -productVersion | cut -d. -f1); [ "$V" -ge 13 ] || { echo "Нужна macOS 13 или новее, здесь $V"; exit 1; } ;;
  Linux-x86_64) ;;
  *) echo "Нужен Mac с процессором Apple M: для Intel сборок bpy 5.3 нет. Здесь $(uname -s) $(uname -m)."; exit 1 ;;
esac
if ! "$PY" -c "import bpy, shapely, cv2, embreex, mapbox_earcut" 2>/dev/null; then
  if command -v uv >/dev/null; then uv venv --clear --python 3.13 "$ROOT/.venv"; uv pip install --python "$PY" -r requirements.txt
  elif command -v python3.13 >/dev/null; then python3.13 -m venv --clear "$ROOT/.venv"; "$PY" -m pip install -r requirements.txt
  else echo "Нужен Python 3.13 или uv. Проще всего: brew install uv"; exit 1; fi
fi
mkdir -p "$W/g/w" "$W/fonts" "$ROOT/out"
[ -d "$W/tx" ] || tar xzf "$D/textures.tgz" -C "$W"
[ -d "$W/trees3" ] || tar xzf "$D/trees.tgz" -C "$W"
[ -d "$W/fonts/oswald" ] || tar xzf "$D/fonts.tgz" -C "$W/fonts"
[ -f "$W/ustyug.json" ] || gzip -dc "$D/ustyug_osm.json.gz" > "$W/ustyug.json"
cd "$W/g"; S="$ROOT/game/src"
[ -f dtm.npz ] || "$PY" "$S/dem.py" "$W/ustyug.json" "$D/dem_raw.npz" dtm.npz
[ -f g2.npz ] || "$PY" "$S/dem2.py" "$W/ustyug.json" "$D/arcticdem_2m" dtm.npz g2.npz 2> dem2.err || { tail -5 dem2.err; exit 1; }
[ -f w/hgt.json ] || "$PY" "$S/heights.py" "$W/ustyug.json" g2.npz w/hgt.json
echo "ГОТОВО. Дальше: ./u build gorod"
