"""Проверка готового .blend: объекты, замкнутость объёмов, текстуры, посадка домов.  python check.py файл.blend relief.npy"""
import sys, time, numpy as np, bpy, bmesh
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); Z = np.load(sys.argv[2], mmap_mode='r'); D = bpy.data
for c in D.collections: print(f'{c.name:32s} объектов {len(c.objects):6d} граней {sum(len(o.data.polygons) for o in c.objects if o.type == "MESH"):9d}')
H = [o for o in D.objects if 'osm' in o]; print('домов отдельными объектами', len(H), 'с адресом', sum(bool(o['адрес']) for o in H), 'осмотрено', sum(bool(o['осмотрен']) for o in H)); L2 = [o for o in D.objects if o.name.endswith('LOD2')]; bad = 0
for o in L2:
    n = len(o.data.edges); u = np.zeros(n, int); e = np.zeros(len(o.data.loops), 'i4'); o.data.loops.foreach_get('edge_index', e); np.add.at(u, e, 1); bad += bool((u != 2).any())
print('объёмов LOD2', len(L2), 'не замкнуто', bad); print('картинок', len(D.images), 'не упаковано', [i.name for i in D.images if not i.packed_file and i.source == 'FILE']); d = []
for o in H:
    x, y, z = o.location; d.append(z-float(Z[int(round(y))+3072, int(round(x))+3584]))
d = np.array(d); print('пол над землёй в центре дома: медиана %.2f, 1%% %.2f, 99%% %.2f, вне -0.5..2.5 м: %d' % (np.median(d), *np.percentile(d, [1, 99]), ((d < -.5) | (d > 2.5)).sum())); print('имена повторяются', sum(o.name[-4:-3] == '.' and o.name[-3:].isdigit() for o in H), round(time.time()-t0, 1), 'с')
