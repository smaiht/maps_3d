"""Сборка сцены Blender: земля, дороги, вода, дома отдельными объектами, деревья, свет.
  python blend.py DIR TEX_DIR TREES_DIR out.blend [--around x,y,r] [--lods]"""
import glob, json, math, os, pickle, sys, time
import numpy as np, bpy
D, TX, TR, OUT = sys.argv[1:5]; opt = lambda k: sys.argv[sys.argv.index(k)+1] if k in sys.argv else None
AR = [float(v) for v in opt('--around').split(',')] if opt('--around') else None; LODS = '--lods' in sys.argv; t0 = time.time(); say = lambda *a: print(round(time.time()-t0, 1), *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; BASE = 0.0


def coll(name, parent=None, hide=False):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c)
    if hide: c.hide_render = True; c.hide_viewport = True
    return c


# ------------------------------------------------------------------ материалы
IM = {}; import texextra; texextra.ensure(TX, TR)
def img(n, data=False):
    if n not in IM:
        p = next((q for q in (f'{TX}/{n}.jpg', f'{TX}/{n}.webp', f'{TX}/{n}.png') if os.path.exists(q)), None); i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; i.pack(); IM[n] = i
    return IM[n]


class NT:
    def __init__(s, name): s.m = bpy.data.materials.get(name) or bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n('ShaderNodeOutputMaterial'); s.p = s.n('ShaderNodeBsdfPrincipled'); s.l(s.p.outputs[0], s.out.inputs[0])
    def n(s, k, **kw):
        q = s.t.nodes.new(k); [setattr(q, a, v) for a, v in kw.items()]; return q
    def l(s, a, b):
        if hasattr(a, 'links'): s.t.links.new(a, b)
        else: b.default_value = a
    def f(s, op, a, b=0., c=0., clamp=False): q = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); [s.l(v, i) for v, i in zip((a, b, c), q.inputs)]; return q.outputs[0]
    def mix(s, a, b, t, mode='MIX'): q = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.l(t, q.inputs[0]); c = [i for i in q.inputs if i.type == 'RGBA']; s.l(a if hasattr(a, 'links') else (*a, 1.), c[0]); s.l(b if hasattr(b, 'links') else (*b, 1.), c[1]); return [o for o in q.outputs if o.type == 'RGBA'][0]
    def ramp(s, v, a, b, lo=0., hi=1.): q = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [s.l(x, q.inputs[i]) for i, x in enumerate((v, a, b, lo, hi))]; return q.outputs[0]
    def attr(s, n): return s.n('ShaderNodeAttribute', attribute_name=n)
    def tex(s, n, vec, scale, data=False, rot=0.): q = s.n('ShaderNodeTexImage', image=img(n, data)); mp = s.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,)*3; mp.inputs['Rotation'].default_value = (0, 0, rot); s.l(vec, mp.inputs[0]); s.l(mp.outputs[0], q.inputs[0]); return q.outputs['Color']
    def noise(s, vec, scale, det=3., rough=.55): q = s.n('ShaderNodeTexNoise'); s.l(vec, q.inputs['Vector']); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = rough; return q.outputs[0]
    def nrm(s, col, k=1., uv=None):
        """Карта: R, G наклон, B шероховатость -> нормаль и шероховатость."""
        a = s.n('ShaderNodeSeparateColor'); s.l(col, a.inputs[0]); c = s.n('ShaderNodeCombineColor'); s.l(a.outputs[0], c.inputs[0]); s.l(a.outputs[1], c.inputs[1]); c.inputs[2].default_value = 1.; m = s.n('ShaderNodeNormalMap'); m.inputs[0].default_value = k; m.uv_map = uv or 'UV'; s.l(c.outputs[0], m.inputs[1]); return m.outputs[0], a.outputs[2]
    def set(s, col=None, rough=None, nor=None, metal=0., spec=None):
        for k, v in (('Base Color', col), ('Roughness', rough), ('Normal', nor), ('Metallic', metal), ('Specular IOR Level', spec)):
            if v is not None: s.l((*v, 1.) if isinstance(v, tuple) else v, s.p.inputs[k])
        return s.m


#          цвет, рельеф, размер м, сила, металл, оттенок
MT = dict(plaster=('plaster_c', 'plaster_n', 3, .9, 0, 1), paint=(None, 'plaster_n', 1.4, .25, 0, 1), boards=('boards_c', 'boards_n', 2.4, 1, 0, 1), siding=('boards_c', 'boards_n', 3.4, .8, 0, 1), logs=('logs_c', 'logs_n', 2.4, 1, 0, 1), brick=('paint_c', 'brick_n', 3, 1.1, 0, 1), panel=('concrete_c', 'concrete_n', 3, .6, 0, 1.5), slate=('slate_c', 'slate_n', 2.4, 1, 0, 1), prof=('prof_c', 'prof_n', 2.3, .9, .1, 1), seam=('metal_c', 'metal_n', 4.8, .8, .25, 1), metal=(None, 'metal_n', 3, .4, .35, 1), bitumen=('bitumen_c', 'bitumen_n', 4, 1, 0, 0), concrete=('concrete_c', 'concrete_n', 2, 1, 0, 1.55), wood=(None, 'wood_n', 1.5, 1, 0, 1), soffit=(None, 'wood_n', 1.5, .6, 0, 1), frame=(None, None, 1, 0, 0, 1), zinc=(None, 'metal_n', 1.7, .35, .55, 1), iron=(None, None, 1, 0, .3, 1),
          paintw=('paint_c', 'paint_n', 3, .55, 0, 1), plasterw=('plasterw_c', 'plaster_n', 3.4, 1, 0, 1), peel=('peel_c', 'peel_n', 4, 1, 0, 1), peel2=('paint_c', 'plaster_n', 3.6, 1, 0, 1), brickr=('brick_c', 'brick_n', 3, 1.1, 0, 1), brickp=('paint_c', 'brick_n', 3, 1.2, 0, 1), brickw=('paint_c', 'brick_n', 3, 1, 0, 1), metalrust=('metalrust_c', 'metalrust_n', 4.8, .8, .2, 1), metalred=('metalred_c', 'metalred_n', 4.8, .8, .05, 1), pavers=('pavers_c', 'pavers_n', 2, 1, 0, 1), soil=('soil_c', 'soil_n', 1.5, 1, 0, 1), boardp=('boardp_c', 'boardp_n', 2.4, 1, 0, 1), woodd=('wood_c', 'wood_n', 1.5, 1, 0, 1), tile=('tile_c', 'tile_n', 2.2, 1, 0, 1), trim=(None, 'plaster_n', 1.4, .22, 0, 1), sign=(None, None, 1, 0, 0, 1), cloth=(None, None, 1, 0, 0, 1), dark=(None, None, 1, 0, 0, 1), decal=(None, None, 1, 0, 0, 1), wire=(None, None, 1, 0, 0, 1))
MT['bricky'] = ('brickg_c', 'brick_n', 3, 1.1, 0, 1)                                                 # облицовочный кирпич любого цвета с тёмным швом
MT['sandp'] = ('sand_c', 'sand_n', 3, 1, 0, 1)                                                      # цветная куча песка у ворот: отдельной строкой, чтобы номера прежних материалов в web.py не сдвинулись
DIM = dict(slate=.86, seam=.60, prof=.72, metal=.75, bitumen=.8, plaster=.80, siding=.82, boards=.88, logs=.9, paint=.85, brick=.85, panel=.8, concrete=.85)
ROUGH = dict(frame=.35, iron=.5, sign=.38, cloth=.85, dark=.9, decal=.9, wire=.7)
RU = dict(plaster='Штукатурка', paint='Краска', boards='Доска', siding='Сайдинг', logs='Сруб', brick='Кирпич', panel='Панель', slate='Шифер', prof='Профлист', seam='Фальц', metal='Металл', bitumen='Битум', concrete='Бетон', wood='Дверь', soffit='Подшивка', frame='Рама', zinc='Оцинковка', iron='Железо', glass='Стекло', glassd='Стекло церквей', gold='Позолота')
V3 = dict(paint='paintw', brick='brickr', metal='seam', wood='woodd', wood2='woodd', boardsv='boards', kraska='paintw')                                       # имена материалов v3 -> здешние


def material(k):
    name = RU.get(k, 'Д_'+k)
    if name in bpy.data.materials: return bpy.data.materials[name]
    s = NT(name); uv = s.n('ShaderNodeUVMap', uv_map='UV').outputs[0]
    if k == 'glass': return s.set(s.tex('glass_c', uv, 1.), .06, spec=.9)
    if k == 'glassd':
        q = s.n('ShaderNodeSeparateXYZ'); s.l(uv, q.inputs[0]); ln = lambda v, per, w: s.f('LESS_THAN', s.f('ABSOLUTE', s.f('SUBTRACT', s.f('FRACT', s.f('DIVIDE', v, per)), .5)), w/per/2); b = s.f('MAXIMUM', ln(q.outputs[0], .42, .05), ln(q.outputs[1], .5, .05)); return s.set(s.mix((.022, .026, .032), (.55, .53, .50), b), s.f('MULTIPLY_ADD', b, .5, .07), spec=.7)
    if k == 'gold': return s.set((.85, .55, .14), .22, metal=1.)
    if k in ('banner', 'banner2'): return s.set(s.tex(k+'_c', uv, 1.), .7)
    if k == 'glow': s.set(s.attr('Color').outputs[0], .5); s.l(s.attr('Color').outputs[0], s.p.inputs['Emission Color']); s.p.inputs['Emission Strength'].default_value = 1.5; return s.m
    if k == 'glassl': return s.set(s.attr('Color').outputs[0], .2)
    if k == 'stain': tx = s.n('ShaderNodeTexImage', image=img('stain_a')); s.l(uv, tx.inputs[0]); s.set((.12, .11, .10), .9); s.l(s.f('MULTIPLY', tx.outputs['Alpha'], .8), s.p.inputs['Alpha']); return s.m
    c, n, size, ns, met, tint = MT.get(k, MT['trim']); col = s.attr('Color').outputs[0]; geo = s.n('ShaderNodeNewGeometry').outputs['Position']; mac = s.ramp(s.noise(geo, .35, 4.), .3, .7, .88, 1.05)
    if c:
        t = s.tex(c, uv, 1/size); g = s.n('ShaderNodeGamma'); col = s.mix(t, col, 1., 'MULTIPLY') if tint else t
        if tint > 1: b = s.n('ShaderNodeBrightContrast') if 0 else None; col = s.mix(col, (tint, tint, tint), 1., 'MULTIPLY')
    h = s.n('ShaderNodeHueSaturation'); s.l(col, h.inputs['Color']); s.l(s.f('MULTIPLY', mac, DIM.get(k, 1.)), h.inputs['Value']); nor = r = None
    if n: nor, r = s.nrm(s.tex(n, uv, 1/size, True), ns)
    if r and k in ('prof', 'seam', 'metalrust', 'metalred'): r = s.f('MULTIPLY_ADD', r, .3, .62)                 # крашеное железо матовое: иначе против солнца любая крыша белая
    return s.set(h.outputs[0], ROUGH.get(k) or (r if r and k not in ('paint', 'trim', 'zinc', 'metal', 'soffit') else .55), nor, met, spec=.18 if k in ('prof', 'seam', 'slate') else None)


def dirt_road(s, p, n1, n2, k):
    """Грунтовка как в панорамах: бурый суглинок со щебнем, укатанные колеи, сырые места, лужи, трава рваным краем. Атрибут r: до оси, до кромки (внутри минус)."""
    q = s.n('ShaderNodeSeparateColor'); s.l(s.attr('r').outputs[0], q.inputs[0]); d, e = q.outputs[0], q.outputs[1]; A, X_, S_ = (lambda a, b: s.f('ADD', a, b)), (lambda a, b: s.f('MULTIPLY', a, b)), (lambda a, b: s.f('SUBTRACT', a, b))
    on = s.ramp(e, .30, .12); n3, n4, n5 = s.noise(p, .55, 3., .6), s.noise(p, .035, 3., .6), s.noise(p, .0042, 1.); d2 = A(d, X_(S_(n1, .5), 1.7)); band = lambda c, w: s.ramp(s.f('ABSOLUTE', S_(d2, c)), w, w*.35)
    rut = X_(s.f('MAXIMUM', band(.85, .52), X_(band(2.25, .5), .65)), on); so, gr = s.tex('soil_c', p, 1/1.5), s.tex('gravel_c', p, 1/2.2)
    loam = s.mix(so, (1.18, 1.22, 1.12), 1., 'MULTIPLY'); stone = s.mix(gr, s.mix((.42, .41, .385), (.56, .585, .61), s.ramp(n5, .50, .57)), 1., 'MULTIPLY'); share = A(s.ramp(n5, .50, .57, .30, .85), X_(S_(n2, .5), 1.6)); share = S_(share, X_(rut, .28)); col = s.mix(loam, stone, s.f('MULTIPLY', share, 1.))
    h = s.n('ShaderNodeHueSaturation'); s.l(col, h.inputs['Color']); s.l(X_(s.ramp(n1, .3, .7, .86, 1.12), s.ramp(rut, 0., 1., 1.08, .74)), h.inputs['Value']); col = h.outputs[0]
    wet = X_(s.ramp(n4, .50, .62), on); col = s.mix(col, s.mix(col, (.52, .47, .42), 1., 'MULTIPLY'), X_(wet, .85)); inn = X_(s.ramp(e, -.30, -.75), on)
    lvl = A(A(X_(n3, .62), X_(n1, .22)), A(X_(rut, .085), X_(wet, .085))); damp = X_(s.ramp(lvl, .545, .574), inn); col = s.mix(col, (.040, .032, .024), X_(damp, .94)); pud = X_(s.ramp(lvl, .5755, .5785), inn)
    if k == 'dirt': col = s.mix(col, s.mix(s.tex('grass_c', p, .5), (1., 1., .75), 1., 'MULTIPLY'), X_(s.ramp(A(X_(n2, .5), X_(n1, .5)), .56, .64), .8)); mid = X_(X_(s.ramp(d, .62, .30), on), s.ramp(n2, .36, .5)); col = s.mix(col, s.mix(s.tex('grass_c', p, .5), (.58, .72, .42), 1., 'MULTIPLY'), mid)
    edge = X_(s.ramp(A(e, X_(S_(A(X_(n2, .5), X_(n3, .5)), .5), 2.6)), -.38, .02), on); return s.mix(col, s.mix(s.tex('grass_c', p, .5), (.38, .50, .27), 1., 'MULTIPLY'), edge), pud


def ground_mats():
    M = {}; wp = lambda s: s.n('ShaderNodeNewGeometry').outputs['Position']
    s = NT('Земля'); p = wp(s); w = s.attr('w'); a = s.n('ShaderNodeSeparateColor'); s.l(w.outputs[0], a.inputs[0]); yard, wood, sand = a.outputs; mead = w.outputs['Alpha']; n1, n2, n3 = s.noise(p, .021, 5., .6), s.noise(p, .11, 4., .6), s.noise(p, .9, 3., .6)
    g1, g2 = s.tex('grass_c', p, 1/2.), s.tex('grass_c', p, 1/3.7, rot=.9); gr = s.mix(g1, g2, s.ramp(s.noise(p, .45, 2.), .42, .58)); lawn = s.mix(gr, (.50, .68, .36), 1., 'MULTIPLY'); dry = s.mix(gr, (.80, .82, .50), 1., 'MULTIPLY'); tall = s.mix(gr, (.52, .66, .36), 1., 'MULTIPLY')
    m = s.mix(tall, dry, s.ramp(s.f('ADD', s.f('MULTIPLY', n1, .6), s.f('MULTIPLY', n2, .4)), .50, .68)); col = s.mix(lawn, m, s.f('MULTIPLY', mead, 1.)); soil = s.mix(s.tex('soil_c', p, 1/1.5), (1.65, 1.42, 1.18), 1., 'MULTIPLY'); trod = s.ramp(s.f('ADD', s.f('MULTIPLY', n2, .55), s.f('MULTIPLY', n3, .45)), .46, .60); col = s.mix(col, soil, s.f('MULTIPLY', s.f('MULTIPLY', yard, trod), .85)); ff = s.mix(s.mix(gr, (.55, .50, .36), 1., 'MULTIPLY'), s.mix(s.tex('soil_c', p, 1/1.9), (1.3, 1.1, .9), 1., 'MULTIPLY'), s.ramp(n3, .45, .62)); col = s.mix(col, ff, wood); sd = s.mix(s.mix(s.tex('sand_c', p, 1/3.), s.tex('gravel_c', p, 1/3.), s.ramp(n2, .42, .6)), (.62, .60, .55), 1., 'MULTIPLY'); col = s.mix(col, sd, s.f('MULTIPLY', sand, s.ramp(s.f('ADD', n2, s.f('MULTIPLY', sand, .5)), .55, .8)))
    es_ = s.n('ShaderNodeSeparateColor'); s.l(s.attr('e').outputs[0], es_.inputs[0]); ed = es_.outputs[0]; verge = s.mix(s.mix(s.tex('soil_c', p, 1/1.5), (1.2, 1.24, 1.12), 1., 'MULTIPLY'), s.mix(s.tex('gravel_c', p, 1/2.2), (.44, .42, .39), 1., 'MULTIPLY'), s.ramp(n3, .4, .65)); col = s.mix(col, verge, s.f('MULTIPLY', s.ramp(s.f('ADD', s.f('MULTIPLY', ed, .8), s.f('MULTIPLY', s.f('SUBTRACT', s.f('ADD', s.f('MULTIPLY', n3, .5), s.f('MULTIPLY', n2, .5)), .5), 1.3)), .50, .78), .9))
    nz = s.n('ShaderNodeSeparateXYZ'); s.l(s.n('ShaderNodeNewGeometry').outputs['Normal'], nz.inputs[0]); steep = s.ramp(s.f('ADD', nz.outputs[2], s.f('MULTIPLY', s.f('SUBTRACT', n3, .5), .18)), .60, .46); col = s.mix(col, s.mix(soil, sd, .4), steep); h = s.n('ShaderNodeHueSaturation'); s.l(col, h.inputs['Color']); s.l(s.ramp(n1, .3, .7, .84, 1.12), h.inputs['Value']); b = s.n('ShaderNodeBump'); b.inputs['Distance'].default_value = .12; b.inputs['Strength'].default_value = .7; s.l(s.f('ADD', s.noise(p, 6., 4., .7), s.f('MULTIPLY', s.noise(p, 1.1, 3.), 2.)), b.inputs['Height']); M['ground'] = M['pad'] = s.set(h.outputs[0], .95, b.outputs[0], spec=.2)
    def road(k, nm, c, n, size, mul, wear, ruts=False):
        s = NT(nm); p = wp(s); t = s.mix(s.mix(s.tex(c, p, 1/size), s.tex(c, p, 1/size*.73, rot=.6), s.ramp(s.noise(p, .3, 2.), .4, .6)), mul, 1., 'MULTIPLY'); n1, n2 = s.noise(p, .16, 5., .6), s.noise(p, 1.7, 4., .6); h = s.n('ShaderNodeHueSaturation'); s.l(s.ramp(n1, .3, .7, 1-wear, 1+wear*.8), h.inputs['Value']); s.l(t, h.inputs['Color']); col = h.outputs[0]
        if k == 'asphalt': cr = s.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); cr.inputs['Scale'].default_value = .33; mv = s.n('ShaderNodeVectorMath', operation='ADD'); s.l(p, mv.inputs[0]); nz = s.n('ShaderNodeTexNoise'); s.l(p, nz.inputs['Vector']); nz.inputs['Scale'].default_value = .8; sc_ = s.n('ShaderNodeVectorMath', operation='SCALE'); s.l(nz.outputs[1], sc_.inputs[0]); sc_.inputs['Scale'].default_value = 1.6; s.l(sc_.outputs[0], mv.inputs[1]); s.l(mv.outputs[0], cr.inputs['Vector']); ck = s.f('MULTIPLY', s.ramp(cr.outputs['Distance'], .022, .004), s.ramp(s.noise(p, .06, 3.), .5, .62)); col = s.mix(col, (.03, .03, .03), s.f('MULTIPLY', ck, .75)); pt = s.ramp(s.noise(p, .05, 1.), .60, .605); col = s.mix(col, s.mix(col, (.62, .62, .64), 1., 'MULTIPLY'), pt)
        pud = None
        if k == 'asphalt':                                                                    # пыль и песок с обочины заходят на край асфальта неровной каймой
            q_ = s.n('ShaderNodeSeparateColor'); s.l(s.attr('r').outputs[0], q_.inputs[0]); e_ = q_.outputs[1]; du = s.f('MULTIPLY', s.ramp(s.f('ADD', e_, s.f('MULTIPLY', s.f('SUBTRACT', s.f('ADD', s.f('MULTIPLY', n1, .6), s.f('MULTIPLY', n2, .4)), .5), 3.4)), -1.35, .15), s.ramp(e_, .30, .12)); col = s.mix(col, s.mix(s.tex('soil_c', p, 1/1.5), (1.25, 1.28, 1.15), 1., 'MULTIPLY'), s.f('MULTIPLY', du, .78))
        if k in ('gravel', 'dirt'): col, pud = dirt_road(s, p, n1, n2, k)
        if k == 'bed': sz = s.n('ShaderNodeSeparateXYZ'); s.l(p, sz.inputs[0]); col = s.mix(col, s.mix(s.tex('sand_c', p, 1/3.), (.55, .50, .42), 1., 'MULTIPLY'), s.ramp(s.f('ADD', sz.outputs[2], s.f('MULTIPLY', s.f('SUBTRACT', n2, .5), .25)), 50.92, 51.30))
        nor, r = s.nrm(s.tex(n, p, 1/size, True), 1.); b = s.n('ShaderNodeBump'); b.inputs['Distance'].default_value = .06 if k != 'asphalt' else .012; b.inputs['Strength'].default_value = .6; s.l(n2, b.inputs['Height']); s.l(s.f('SUBTRACT', .6, s.f('MULTIPLY', pud, .6)), b.inputs['Strength']) if pud is not None else None; return s.set(col, (.92 if k != 'asphalt' else .86) if pud is None else s.ramp(pud, 0., 1., .94, .05), b.outputs[0], spec=.3)
    M['asphalt'] = road('asphalt', 'Асфальт', 'asphalt_c', 'asphalt_n', 2.5, (.30, .30, .305), .22); M['gravel'] = road('gravel', 'Щебёнка', 'gravel_c', 'gravel_n', 3., (.54, .49, .43), .28); M['dirt'] = road('dirt', 'Грунтовка', 'soil_c', 'soil_n', 1.5, (1.18, 1.08, .93), .28); M['concrete'] = road('concrete', 'Бетонка', 'concrete_c', 'concrete_n', 2., (.95, .95, .93), .15); M['paving'] = road('paving', 'Плитка', 'pavers_c', 'pavers_n', 2., (.60, .57, .54), .16); M['planks'] = road('planks', 'Настил', 'boards_c', 'boards_n', 2.4, (.42, .36, .28), .15); M['sand'] = road('sand', 'Песок', 'sand_c', 'sand_n', 3., (1, 1, 1), .1); M['kerb'] = road('kerb', 'Бордюр', 'concrete_c', 'concrete_n', 2., (.92, .90, .86), .2); M['ballast'] = road('ballast', 'Балласт', 'gravel_c', 'gravel_n', 2., (.9, .92, .95), .15); M['bed'] = road('bed', 'Дно', 'sand_c', 'sand_n', 3., (.42, .42, .36), .2)
    for k in ('asphalt', 'concrete', 'paving', 'planks', 'gravel', 'sand', 'dirt'): M['f_'+k] = M[k]
    return M


def water_mat():
    s = NT('Вода'); p = s.n('ShaderNodeNewGeometry').outputs['Position']; b = s.n('ShaderNodeBump'); b.inputs['Distance'].default_value = .05; b.inputs['Strength'].default_value = .35; s.l(s.f('ADD', s.noise(p, .55, 4., .6), s.f('MULTIPLY', s.noise(p, .06, 3.), 3.)), b.inputs['Height']); s.set((.022, .030, .024), .05, b.outputs[0], spec=.6); s.p.inputs['IOR'].default_value = 1.33; return s.m


# ------------------------------------------------------------------ меши
def mesh(name, V, loops, sizes, mi, mats, uv=None, col=None, nor=None, smooth=False, attrs=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, 'f4'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', np.asarray(loops, 'i4')); st = np.zeros(len(sizes), 'i4'); st[1:] = np.cumsum(sizes)[:-1]; me.polygons.add(len(sizes)); me.polygons.foreach_set('loop_start', st)
    me.polygons.foreach_set('material_index', np.asarray(mi, 'i4')); me.polygons.foreach_set('use_smooth', np.full(len(sizes), smooth)); [me.materials.append(m) for m in mats]
    if uv is not None: me.uv_layers.new(name='UV', do_init=False).data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    if col is not None: me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER').data.foreach_set('color_srgb', np.asarray(col, 'f4').ravel())
    for k, v in (attrs or {}).items(): me.attributes.new(k, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.asarray(v, 'f4').ravel())
    me.update(calc_edges=True)
    if nor is not None: me.normals_split_custom_set_from_vertices(np.asarray(nor, 'f4'))
    return me


def obj(name, me, c, loc=(0, 0, 0)): o = bpy.data.objects.new(name, me); o.location = loc; c.objects.link(o); return o


def weld(v): q = np.round(np.asarray(v, 'f8')*1000).astype(np.int64)+(1 << 20); _, i, j = np.unique((q[:, 0] << 42) | (q[:, 1] << 21) | q[:, 2], return_index=True, return_inverse=True); return np.asarray(v)[i], j.ravel()


inr = lambda x, y, pad=0.: AR is None or math.hypot(x-AR[0], y-AR[1]) < AR[2]+pad
from importlib import util as _u
CLS = ['ground', 'bed', 'asphalt', 'concrete', 'paving', 'planks', 'gravel', 'sand', 'dirt', 'kerb', 'f_asphalt', 'f_concrete', 'f_paving', 'f_planks', 'f_gravel', 'f_sand', 'f_dirt', 'ballast', 'pad']


def grass_nodes():
    """Трава пучками только возле камеры и только в рендере: гуще у ног, реже к 55 м."""
    s = NT('Травинки'); u = s.n('ShaderNodeUVMap', uv_map='UV').outputs[0]; q = s.n('ShaderNodeSeparateXYZ'); s.l(u, q.inputs[0]); rn = s.n('ShaderNodeObjectInfo').outputs['Random']; g = s.mix((.022, .040, .008), (.078, .132, .026), q.outputs[1]); g = s.mix(g, (.21, .19, .075), s.f('MULTIPLY', s.f('MULTIPLY', rn, rn), .26)); s.set(g, .7, spec=.15); tr = s.n('ShaderNodeBsdfTranslucent'); s.l(g, tr.inputs[0]); mx = s.n('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; s.l(s.p.outputs[0], mx.inputs[1]); s.l(tr.outputs[0], mx.inputs[2]); s.l(mx.outputs[0], s.out.inputs[0])
    c = coll('Трава образцы'); r = np.random.default_rng(2)
    for t in range(4):
        V, F, U, o = [], [], [], 0
        for b in range(22 if t < 3 else 14):
            a, ln, le, d = r.uniform(0, 6.283), r.uniform(.05, .16)*(1 if t < 3 else 2.4), r.uniform(.15, .9), r.uniform(0, .16); x0, y0, w = math.cos(a*1.7)*d, math.sin(a*1.7)*d, r.uniform(.0025, .0050); dx, dy = math.cos(a), math.sin(a)
            for k in range(4): h = k/3; z = ln*(h-.25*le*h*h); f = ln*le*h*h*.8; ww = w*(1-h)**.6 if k < 3 else .0004; V += [(x0+dx*f-dy*ww, y0+dy*f+dx*ww, z-.01), (x0+dx*f+dy*ww, y0+dy*f-dx*ww, z-.01)]; U += [(0, h), (1, h)]
            F += [(o+2*k, o+2*k+1, o+2*k+3, o+2*k+2) for k in range(3)]; o += 8
        F = np.array(F); me = mesh(f'Пучок {t}', V, F.ravel(), np.full(len(F), 4), np.zeros(len(F)), [s.m], uv=np.array(U)[F.ravel()], smooth=True); obj(me.name, me, c, (t, -9010, 0))
    bpy.context.view_layer.layer_collection.children['Трава образцы'].exclude = True
    ng = bpy.data.node_groups.new('Трава у камеры', 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = ng.nodes; l = ng.links.new
    def M(op, a, b=0., cl=False):
        q = N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = cl
        for v, i in ((a, q.inputs[0]), (b, q.inputs[1])):
            if hasattr(v, 'links'): l(v, i)
            else: i.default_value = v
        return q.outputs[0]
    a, b = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); cam = N.new('GeometryNodeInputActiveCamera'); oi = N.new('GeometryNodeObjectInfo'); oi.transform_space = 'RELATIVE'; l(cam.outputs[0], oi.inputs['Object']); ps = N.new('GeometryNodeInputPosition')
    def dist(): v = N.new('ShaderNodeVectorMath'); v.operation = 'DISTANCE'; l(ps.outputs[0], v.inputs[0]); l(oi.outputs['Location'], v.inputs[1]); return v.outputs['Value']
    nf = N.new('GeometryNodeInputMeshFaceArea') if 0 else None; vp = N.new('GeometryNodeIsViewport'); sel = N.new('GeometryNodeSwitch'); sel.input_type = 'GEOMETRY'; cut = N.new('GeometryNodeSeparateGeometry'); cut.domain = 'FACE'; l(a.outputs[0], cut.inputs[0]); cmpd = M('LESS_THAN', dist(), 78.); l(cmpd, cut.inputs['Selection']); sub = N.new('GeometryNodeSubdivideMesh'); l(cut.outputs[0], sub.inputs[0]); sub.inputs['Level'].default_value = 2
    dp = N.new('GeometryNodeDistributePointsOnFaces'); l(sub.outputs[0], dp.inputs[0]); D_ = dist(); fall = M('MULTIPLY', M('POWER', M('SUBTRACT', 1., M('DIVIDE', D_, 58.), True), 2.2), 46.); at = N.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT_COLOR'; at.inputs['Name'].default_value = 'w'; sp = N.new('FunctionNodeSeparateColor'); l([o for o in at.outputs if o.type == 'RGBA'][0], sp.inputs[0]); ae = N.new('GeometryNodeInputNamedAttribute'); ae.data_type = 'FLOAT_COLOR'; ae.inputs['Name'].default_value = 'e'; se = N.new('FunctionNodeSeparateColor'); l([o for o in ae.outputs if o.type == 'RGBA'][0], se.inputs[0]); k = M('SUBTRACT', 1., M('ADD', M('MULTIPLY', sp.outputs[2], 1.2), M('MULTIPLY', sp.outputs[1], .7)), True); k = M('MULTIPLY', k, M('MULTIPLY', M('SUBTRACT', 1.15, M('MULTIPLY', se.outputs[0], .75), True), M('SUBTRACT', 1., se.outputs[1], True))); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .55; l(ps.outputs[0], no.inputs['Vector']); k = M('MULTIPLY', k, M('MULTIPLY', M('SUBTRACT', no.outputs[0], .25, True), 2.4)); l(M('MULTIPLY', fall, k), dp.inputs['Density'])
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = c; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ins = N.new('GeometryNodeInstanceOnPoints'); l(dp.outputs[0], ins.inputs['Points']); l(ci.outputs[0], ins.inputs['Instance']); ins.inputs['Pick Instance'].default_value = True; rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'; rv.inputs[0].default_value = (-.15, -.15, 0); rv.inputs[1].default_value = (.15, .15, 6.283); e2 = N.new('FunctionNodeEulerToRotation'); l(rv.outputs[0], e2.inputs[0]); l(e2.outputs[0], ins.inputs['Rotation']); r2 = N.new('FunctionNodeRandomValue'); r2.data_type = 'FLOAT'; fl = [q for q in r2.inputs if q.type == 'VALUE' and q.name in ('Min', 'Max')]; fl[0].default_value, fl[1].default_value = .7, 1.5; ro = [q for q in r2.outputs if q.type == 'VALUE'][0]; sc_ = M('MULTIPLY', M('MULTIPLY', ro, M('ADD', 1., M('MULTIPLY', sp.outputs[0], -.25))), M('ADD', 1., M('MULTIPLY', dist(), .016))); l(sc_, ins.inputs['Scale'])
    jn = N.new('GeometryNodeJoinGeometry'); l(a.outputs[0], jn.inputs[0]); l(ins.outputs[0], jn.inputs[0]); l(vp.outputs[0], sel.inputs[0]); l(jn.outputs[0], sel.inputs[1]); l(a.outputs[0], sel.inputs[2]); l(sel.outputs[0], b.inputs[0]); return ng


def ground():
    import obs; GM = ground_mats(); cg, cr = coll('Земля'), coll('Дороги'); n = 0; gg = grass_nodes()
    for f in sorted(glob.glob(D+'/ground/*.npz')):
        ti, tj = map(int, os.path.basename(f)[:-4].split('_')); x0, y0 = -3584+tj*256, -3072+ti*256
        if not inr(x0+128, y0+128, 190): continue
        q = np.load(f); v, F, c = q['v'], q['f'], q['c']; g = np.isin(c, (0, 1, 18))
        for nm, m, cc in (('Земля', g, cg), ('Дорога', ~g, cr)):
            if not m.any(): continue
            T = F[m]; u, inv = np.unique(T, return_inverse=True); k = np.unique(c[m]); me = mesh(f'{nm}_{tj:02d}_{ti:02d}', v[u]-[x0, y0, 0], inv.ravel(), np.full(len(T), 3), np.searchsorted(k, c[m]), [GM[CLS[i]] for i in k], nor=q['n'][u], smooth=True, attrs=dict(w=np.where((obs.bare(v[u]) if obs.AREA else np.zeros(len(u), bool))[:, None], [0., 0., 1., 0.], q['w'][u]/255.), e=np.repeat(np.isin(u, np.unique(F[(c >= 2) & (c <= 8) & (c != 4)])).astype('f4')[:, None], 4, 1)*[1, 0, 1, 1]+obs.nograss(v, T)[u][:, None]*[0, 1, 0, 0]) if nm == 'Земля' else dict(r=np.column_stack([q['r'][u], 0*u, 0*u+1])), uv=(v[u][inv.ravel(), :2]-[x0, y0]) if nm == 'Дорога' else None); ob = obj(me.name, me, cc, (x0, y0, 0)); n += len(T)
            if nm == 'Земля': ob.modifiers.new('Трава у камеры', 'NODES').node_group = gg
    say('земля и дороги', n)


def water():
    import shapely, mapbox_earcut as ec; N = pickle.load(open(D+'/net.pkl', 'rb')); c = coll('Вода'); m = water_mat(); A = [('Сухона и Северная Двина', N['river'].buffer(2.5), 51.0)]+[(f'Озеро {i}', g.buffer(2.), z) for i, g, z in N['lakes']]
    for nm, g, z in A:
        V, F, o = [], [], 0
        for p in shapely.get_parts(g.simplify(.15)):
            r = [np.asarray(q.coords)[:-1, :2] for q in (p.exterior, *p.interiors)]; v = np.concatenate(r); ix = ec.triangulate_float64(v, np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1, 3); a, b = v[ix[:, 1]]-v[ix[:, 0]], v[ix[:, 2]]-v[ix[:, 0]]; s = a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]; ix[s < 0] = ix[s < 0][:, ::-1]; V.append(v); F.append(ix+o); o += len(v)
        V, F = np.concatenate(V), np.concatenate(F); me = mesh(nm, np.column_stack([V, np.full(len(V), z)]), F.ravel(), np.full(len(F), 3), np.zeros(len(F)), [m]); obj(nm, me, c)
    say('вода', len(A)); return N


def houses():
    sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'survey.json'); SEEN = set(json.load(open(sp))) if os.path.exists(sp) else set()
    H = pickle.load(open(D+'/houses.pkl', 'rb')); H.update(pickle.load(open(D+'/houses_near.pkl', 'rb')) if os.path.exists(D+'/houses_near.pkl') else {}); OF_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'outlines.json'); [H.pop(int(i), None) for i, o in (json.load(open(OF_, encoding='utf8')) if os.path.exists(OF_) else {}).items() if o.get('gone')]; DT = pickle.load(open(D+'/detail.pkl', 'rb')) if os.path.exists(D+'/detail.pkl') else {}; C = [coll('Дома'), *([coll('Дома LOD1', hide=True), coll('Дома LOD2 объём', hide=True)] if LODS else [])]; ns = [0, 0, 0]; own = {k for k in DT if isinstance(k, int)}
    for i, h in H.items():
        x, y, z = h['o']
        if not inr(x, y): continue
        t = h['t']; ad = ' '.join(q for q in (t.get('addr:street'), t.get('addr:housenumber')) if q); nm = f"Дом {ad or t.get('name') or 'без адреса'} #{i}"
        for l, c in enumerate(C):
            if l == 0 and i in own and 'plus' not in h: continue
            p = h['lods'][l]
            if l == 0 and i in own: p, (x, y, z) = h['plus']; nm += ' крылья'
            k = len(p['v']); vq, vi = weld(p['v']); me = mesh(nm+('' if l == 0 else f' LOD{l}'), vq, vi.ravel(), p['n'], p['mi'], [material(m if l < 2 else {'wall': 'plaster', 'roof': 'seam'}.get(m, m)) for m in p['mats']], uv=p['uv'], col=np.column_stack([np.clip(p['c'], 0, 1).repeat(p['n'], 0), np.ones(k)])); me.validate() if 0 else None; o = obj(me.name, me, c, (x, y, z)); ns[l] += len(p['n'])
            if l == 0: o['osm'] = str(i); o['адрес'] = ad; o['этажей'] = float(h['info'].get('fl', 0) or 0); o['высота_м'] = float(h['info'].get('h', 0)); o['осмотрен'] = bool(h['info'].get('seen')) or o['osm'] in SEEN; [o.__setitem__('название', t['name']) for _ in (1,) if t.get('name')]
    say('дома', len(H), ns); cd = coll('Советский проспект подробно')
    for key, q in DT.items():
        if key in ('trees', 'tufts'): continue
        q['name'] = {'b95': 'Советский проспект 95', 'b68': 'Советский проспект 68'}.get(q['name'], q['name'])
        if key in ('trees', 'tufts') or not (inr(q['o'][0], q['o'][1], 60) or key == 'street' and any(inr(*p, 5) for p in np.concatenate([a[1][::50, :2] for a in q['parts']])+q['o'][:2])): continue      # улица длинная: без неё в куске остаётся дыра
        V, L, mi, U, C_, N_, ms = [], [], [], [], [], [], []; o = 0
        for m, P, Nn, Uv, Cc, I in q['parts']: V.append(P); L.append(I.ravel()+o); mi.append(np.full(len(I), len(ms))); U.append(Uv[I.ravel()]); C_.append(Cc[I.ravel()]); N_.append(Nn); ms.append(MATD(m)); o += len(P)
        V, L, mi, U, C_, N_ = map(np.concatenate, (V, L, mi, U, C_, N_)); C_ = np.column_stack([np.clip(C_[:, :3], 0, 1), np.ones(len(C_))]); nm = f"Дом {q['name']} #{key} подробно" if isinstance(key, int) else q['name']; me = mesh(nm, V, L, np.full(len(mi), 3), mi, ms, uv=U, col=C_, nor=N_, smooth=True); ob = obj(nm, me, cd, tuple(q['o'])); ob['адрес'] = q['name']; ob['осмотрен'] = True; isinstance(key, int) and ob.__setitem__('osm', str(key))
    say('подробный отрезок', len(DT))
    return DT


def MATD(m):
    if m in ('asphalt', 'grass'): return bpy.data.materials['Асфальт' if m == 'asphalt' else 'Газон']
    return material(V3.get(m, m))


def lawn_mat(): s = NT('Газон'); p = s.n('ShaderNodeNewGeometry').outputs['Position']; g = s.mix(s.mix(s.tex('grass_c', p, .5), s.tex('grass_c', p, .27, rot=.9), s.ramp(s.noise(p, .45, 2.), .42, .58)), (.85, .9, .68), 1., 'MULTIPLY'); h = s.n('ShaderNodeHueSaturation'); s.l(g, h.inputs['Color']); s.l(s.ramp(s.noise(p, .3, 4.), .3, .7, .8, 1.15), h.inputs['Value']); return s.set(h.outputs[0], .95, spec=.2)


# ------------------------------------------------------------------ деревья
def tree_meshes():
    import struct; c = coll('Деревья образцы'); IDX = json.load(open(TR+'/index.json')); out = {}
    def leafm(n, tint): s = NT('Листва_'+n); tx = s.n('ShaderNodeTexImage', image=img(n+'_a')); s.l(s.n('ShaderNodeUVMap', uv_map='UV').outputs[0], tx.inputs[0]); oi = s.n('ShaderNodeObjectInfo').outputs['Random']; h = s.n('ShaderNodeHueSaturation'); s.l(s.mix(tx.outputs[0], tint, 1., 'MULTIPLY'), h.inputs['Color']); s.l(s.f('MULTIPLY_ADD', oi, .3, .82), h.inputs['Value']); h.inputs['Saturation'].default_value = .97 if n in ('tw_spruce', 'tw_pine') else .86; s.l(s.f('MULTIPLY_ADD', oi, .03, .485), h.inputs['Hue']); df = s.n('ShaderNodeBsdfTranslucent'); s.l(h.outputs[0], df.inputs[0]); mx = s.n('ShaderNodeMixShader'); mx.inputs[0].default_value = .30; s.set(h.outputs[0], .75, spec=.08); s.l(s.p.outputs[0], mx.inputs[1]); s.l(df.outputs[0], mx.inputs[2]); tp = s.n('ShaderNodeBsdfTransparent'); m2 = s.n('ShaderNodeMixShader'); s.l(s.f('GREATER_THAN', tx.outputs['Alpha'], .42), m2.inputs[0]); s.l(tp.outputs[0], m2.inputs[1]); s.l(mx.outputs[0], m2.inputs[2]); s.l(m2.outputs[0], s.out.inputs[0]); return s.m
    LM = {k: leafm(k, t) for k, t in dict(tw_linden=(.355, .385, .32), tw_birch=(.47, .50, .36), tw_spruce=(.80, .84, .80), tw_shrub=(.46, .48, .43), tw_pine=(.74, .77, .65), tw_willow=(.50, .51, .48), tw_rowan=(.46, .48, .42), tw_weed=(.62, .60, .50)).items() if os.path.exists(f'{TX}/{k}_a.webp')}; BM = {}
    for b in ('barko', 'barkb'): s = NT('Кора_'+b); BM[b] = s.set(s.mix(s.tex(b+'_c', s.n('ShaderNodeUVMap', uv_map='UV').outputs[0], 1.), (.8, .78, .74) if b == 'barko' else (1., 1., 1.), 1., 'MULTIPLY'), .95)
    s = NT('Кора_barkp'); z_ = s.n('ShaderNodeSeparateXYZ'); s.l(s.n('ShaderNodeTexCoord').outputs['Object'], z_.inputs[0]); BM['barkp'] = s.set(s.mix(s.tex('barko_c', s.n('ShaderNodeUVMap', uv_map='UV').outputs[0], 1.), s.mix((.78, .72, .68), (1.75, .95, .52), s.ramp(z_.outputs[2], .16, .42)), 1., 'MULTIPLY'), .95)      # сосна: снизу серо-бурая, выше рыжая
    for lod in (0, 1, 2):
        for q in IDX:
            V, L, U, mi, o = [], [], [], [], 0
            for k, p in enumerate('bl'): raw = open(f"{TR}/{q['name']}{lod}_{p}.bin", 'rb').read(); n, ni = struct.unpack('<II', raw[:8]); A = np.frombuffer(raw, '<f4', n*8, 8); P, Uv = A[:n*3].reshape(-1, 3)/q['h'], A[n*6:].reshape(-1, 2); I = np.frombuffer(raw, '<u4', ni, 8+n*32); V.append(np.column_stack([P[:, 0], -P[:, 2], P[:, 1]])); L.append(I+o); U.append(Uv[I]); mi.append(np.full(ni//3, k)); o += n
            V, L, U, mi = map(np.concatenate, (V, L, U, mi)); me = mesh(f"{q['name']}_{lod}", V, L, np.full(len(mi), 3), mi, [BM[q['bark']], LM[q['leaf']]], uv=U, smooth=True); ob = obj(me.name, me, c, (len(out)*1.2, -9000, 0)); out[q['name'], lod] = ob
    c.hide_render = False; lc = bpy.context.view_layer.layer_collection.children['Деревья образцы']; lc.exclude = True; return out, IDX


def scatter(name, P, ob, c, vis=.15):
    """Экземпляры образца на точках: P = x, y, z, высота, поворот."""
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P[:, :3].astype('f4').ravel()); me.attributes.new('h', 'FLOAT', 'POINT').data.foreach_set('value', P[:, 3].astype('f4')); me.attributes.new('rot', 'FLOAT', 'POINT').data.foreach_set('value', P[:, 4].astype('f4')); o = obj(name, me, c); ng = bpy.data.node_groups.get('Рассадка '+ob.name)
    if not ng:
        ng = bpy.data.node_groups.new('Рассадка '+ob.name, 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = ng.nodes; l = ng.links.new; a, b = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); inst = N.new('GeometryNodeInstanceOnPoints'); oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = ob; oi.inputs['As Instance'].default_value = True; h = N.new('GeometryNodeInputNamedAttribute'); h.data_type = 'FLOAT'; h.inputs['Name'].default_value = 'h'; r = N.new('GeometryNodeInputNamedAttribute'); r.data_type = 'FLOAT'; r.inputs['Name'].default_value = 'rot'; cx = N.new('ShaderNodeCombineXYZ'); l(r.outputs[0], cx.inputs[2]); eu = N.new('FunctionNodeEulerToRotation'); l(cx.outputs[0], eu.inputs[0]); sz = N.new('ShaderNodeCombineXYZ'); [l(h.outputs[0], sz.inputs[k]) for k in range(3)]
        vp = N.new('GeometryNodeIsViewport'); rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'BOOLEAN'; pb = [q for q in rv.inputs if q.name == 'Probability'][0]; pb.default_value = vis; sw = N.new('GeometryNodeSwitch'); sw.input_type = 'BOOLEAN'; l(vp.outputs[0], sw.inputs[0]); sw.inputs[1].default_value = True; l([q for q in rv.outputs if q.type == 'BOOLEAN'][0], sw.inputs[2]); l(sw.outputs[0], inst.inputs['Selection']); l(a.outputs[0], inst.inputs['Points']); l(oi.outputs['Geometry'], inst.inputs['Instance']); l(eu.outputs[0], inst.inputs['Rotation']); l(sz.outputs[0], inst.inputs['Scale']); l(inst.outputs[0], b.inputs[0])
    o.modifiers.new('Рассадка', 'NODES').node_group = ng; return o


def trees(DT):
    T, IDX = tree_meshes(); c = coll('Деревья'); P = np.load(D+'/trees.npy') if os.path.exists(D+'/trees.npy') else np.zeros((0, 6)); nm = [q['name'] for q in IDX]
    import obs; RZ = np.load(D+'/relief.npy', mmap_mode='r'); P = obs.trees(P, lambda x, y: float(RZ[int(round(y))+3072, int(round(x))+3584]))      # увиденные деревья вместо условных
    if len(P): P = P[[inr(x, y) for x, y in P[:, :2]]] if AR else P
    for s in range(len(nm)):
        q = P[P[:, 5] == s]
        if len(q) and AR: d = np.hypot(q[:, 0]-AR[0], q[:, 1]-AR[1]); [scatter(f'{nm[s]} {k}', a, T[nm[s], lod], c, 1.) for k, lod, a in (('вблизи', 0, q[d < 75]), ('дальше', 1, q[d >= 75])) if len(a)]      # кусок: рядом с камерой подробные
        elif len(q): d = np.hypot(q[:, 0], q[:, 1]); [scatter(f'{nm[s]} {k}', a, T[nm[s], lod], c) for k, lod, a in (('город', 1, q[d < 1500]), ('окраины', 2, q[d >= 1500])) if len(a)]
    tr = DT.get('trees')
    if tr is not None and inr(tr[0, 0], tr[0, 1], 200):
        tr = tr[obs.free(tr)]
        for s in range(len(nm)):
            q = tr[tr[:, 5] == s]
            if len(q): scatter(f'{nm[s]} проспект', q[:, :5], T[nm[s], 0], c, 1.)
    say('деревьев', len(P))


def light():
    w = bpy.data.worlds.new('Небо'); sc.world = w; w.use_nodes = True; t = w.node_tree; sk = t.nodes.new('ShaderNodeTexSky'); ty = [i.identifier for i in sk.bl_rna.properties['sky_type'].enum_items]; sk.sky_type = 'MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in ty else ty[-1]; sk.sun_elevation = math.radians(36); sk.sun_rotation = math.radians(232); sk.sun_size = math.radians(.8); bg = t.nodes['Background'] if 'Background' in t.nodes else t.nodes.new('ShaderNodeBackground'); t.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .30
    N = t.nodes; L = t.links.new; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sx.inputs[0]); mz = N.new('ShaderNodeMath'); mz.operation = 'MAXIMUM'; L(sx.outputs[2], mz.inputs[0]); mz.inputs[1].default_value = .04; dv = N.new('ShaderNodeVectorMath'); dv.operation = 'DIVIDE'; L(tc.outputs['Generated'], dv.inputs[0]); cb = N.new('ShaderNodeCombineXYZ'); [L(mz.outputs[0], cb.inputs[k]) for k in range(3)]; L(cb.outputs[0], dv.inputs[1]); nz = N.new('ShaderNodeTexNoise'); L(dv.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = .62; nz.inputs['Detail'].default_value = 9.; nz.inputs['Roughness'].default_value = .56; nz.inputs['Distortion'].default_value = .25; mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L(nz.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .52; mr.inputs[2].default_value = .74; mr.inputs[4].default_value = .85; hz = N.new('ShaderNodeMapRange'); L(sx.outputs[2], hz.inputs[0]); hz.inputs[1].default_value = .02; hz.inputs[2].default_value = .22; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(mr.outputs[0], mu.inputs[0]); L(hz.outputs[0], mu.inputs[1]); mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'; ci = [i for i in mc.inputs if i.type == 'RGBA']; L(mu.outputs[0], mc.inputs[0]); L(sk.outputs[0], ci[0]); ci[1].default_value = (5.2, 5.25, 5.4, 1); L([o for o in mc.outputs if o.type == 'RGBA'][0], bg.inputs[0])
    if 'World Output' not in t.nodes: o = t.nodes.new('ShaderNodeOutputWorld'); t.links.new(bg.outputs[0], o.inputs[0])
    vs = sc.view_settings; q = [('Khronos PBR Neutral', 'None', -1.95), ('AgX', 'AgX - Punchy', -1.5)]      # нейтральная кривая: цвет из survey.json на солнечной стене выходит на кадре почти таким же, AgX высветлял тёмные стены и гасил небо; баланс белого: наличники белые, а не кремовые
    for a, b, e in q:
        try: vs.view_transform = a; vs.look = b; vs.exposure = e; break
        except TypeError: pass
    try: vs.use_white_balance = True; vs.white_balance_temperature = 5600; vs.white_balance_tint = 0
    except AttributeError: pass


def setup():
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = 64; cy.use_denoising = True; cy.max_bounces = 5; cy.transparent_max_bounces = 40; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.unit_settings.system = 'METRIC'; cam = bpy.data.cameras.new('Камера'); cam.clip_end = 20000; cam.clip_start = .2; o = bpy.data.objects.new('Камера', cam); sc.collection.objects.link(o); sc.camera = o; 
    vl = sc.view_layers[0]; vl.use_pass_mist = True; ms = sc.world.mist_settings; ms.start, ms.depth, ms.falloff = 120, 14500, 'LINEAR'
    try:                                                                                    # лёгкая дымка вдали, накладывается после рендера
        g = bpy.data.node_groups.new('Дымка', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a = g.nodes.new('CompositorNodeRLayers'); q = g.nodes.new('NodeGroupOutput')
        lt = g.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; g.links.new(a.outputs['Mist'], lt.inputs[0]); lt.inputs[1].default_value = .9995; k_ = g.nodes.new('ShaderNodeMath'); k_.operation = 'MULTIPLY'; g.links.new(a.outputs['Mist'], k_.inputs[0]); k_.inputs[1].default_value = .85; z = g.nodes.new('ShaderNodeMath'); z.operation = 'MULTIPLY'; g.links.new(k_.outputs[0], z.inputs[0]); g.links.new(lt.outputs[0], z.inputs[1])
        m = g.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; c = [k for k in m.inputs if k.type == 'RGBA']; g.links.new(z.outputs[0], m.inputs[0]); g.links.new(a.outputs['Image'], c[0]); c[1].default_value = (1.05, 1.22, 1.45, 1); g.links.new([k for k in m.outputs if k.type == 'RGBA'][0], q.inputs[0]); sc.compositing_node_group = g; sc.render.compositor_device = 'CPU'
    except Exception as ex: say('дымка не поставлена', ex)
    o.location = (-100, -700, 350); o.rotation_euler = (math.radians(62), 0, 0)


if __name__ == '__main__':
    lawn_mat(); ground(); N = water(); DT = houses(); trees(DT); light(); setup()
    for f in ('extra', 'special'):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f+'.py')
        if os.path.exists(p): exec(compile(open(p, encoding='utf8').read(), p, 'exec'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True); say('сохранено', round(os.path.getsize(OUT)/1e6, 1), 'МБ')
