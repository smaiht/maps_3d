"""Полный круг с точки панорамы в НАСТОЯЩЕЙ веб-версии (web/examples/kadr.rs: тот же движок, шейдеры и плитки out/web/data, без браузера).
   ./u krug "ДОЛГ,ШИР[,азимут первого кадра]" ИМЯ [азимуты через запятую]   -> out/krug_ИМЯ_130.jpg ... и лист out/krug_ИМЯ.jpg 2x2 с азимутами
   ./u krug "ДОЛГ,ШИР" ИМЯ 130,210,300,35   ровно те азимуты, на которых снята панорама; "x,y" в метрах, если место камеры решил bun
   Окружение: PITCH=3, FOV=98.2, EYE=2.5 (высота камеры над землёй), W=1536 H=768, HOUR=10.5 (солнце, как у большинства панорам 2025 года), BEZ=деревья
Перед этим обновить выгрузку: ./u web место (x,y,радиус) или ./u web строить."""
import sys, os, subprocess, glob
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); E = os.environ


def binary():
    b = R+'/work/web-target/kadr/examples/kadr'; src = [p for p in glob.glob(R+'/web/**/*', recursive=True) if p.endswith(('.rs', '.wgsl', '.toml'))]
    if not os.path.exists(b) or max(os.path.getmtime(p) for p in src) > os.path.getmtime(b): subprocess.run(['cargo', 'build', '--profile', 'kadr', '--example', 'kadr'], cwd=R+'/web', env=dict(E, CARGO_TARGET_DIR=R+'/work/web-target'), check=True, stderr=subprocess.DEVNULL)
    return b


def main():
    from PIL import Image, ImageDraw
    p = [float(v) for v in sys.argv[1].split(',')]; name = sys.argv[2]; a0 = p[2] if len(p) > 2 else 0.
    az = [float(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else [(a0+90*i) % 360 for i in range(4)]
    w, h = int(E.get('W', 1536)), int(E.get('H', 768)); v = [f"krug_{name}_{a:g}:{p[0]},{p[1]},{a:g},{E.get('PITCH', '3')},{E.get('FOV', '98.2')},{E.get('EYE', '2.5')}" for a in az]
    r = subprocess.run([binary(), R+'/out/web/data', R+'/out', str(w), str(h), *v], capture_output=True, text=True, env=dict(E, HOUR=E.get('HOUR', '10.5'))); print(r.stdout[-1500:], r.stderr[-1500:] if r.returncode else ''); r.check_returncode()
    n = 2 if len(az) > 1 else 1; s = Image.new('RGB', (w, h*((len(az)+n-1)//n)//n), 'white'); d = ImageDraw.Draw(s)
    for i, a in enumerate(az): x, y = i % n*w//n, i//n*h//n; s.paste(Image.open(f'{R}/out/krug_{name}_{a:g}.jpg').resize((w//n, h//n), Image.LANCZOS), (x, y)); d.rectangle((x+4, y+4, x+44, y+20), fill='white'); d.text((x+8, y+6), f'{a:g}', fill='black')
    s.save(f'{R}/out/krug_{name}.jpg', quality=90); print(f'out/krug_{name}.jpg')


main()
