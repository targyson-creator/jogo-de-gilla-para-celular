# BACKROOMS NOVA (feita do zero): labirinto amarelo, escritório, sala dourada, sala afundada e salão com rampa.
# Coordenadas do jogo (x, y pra cima, z). Sai: backrooms.glb + col.json (caixas de colisão e partes especiais).
import bpy, math, os, json, random
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(2027)
CELL, N, O = 4.0, 15, -30.0
H0, HA = 3.0, 7.0
REG = {}
def reg(name, cx0, cx1, cz0, cz1):
    for i in range(cx0, cx1+1):
        for j in range(cz0, cz1+1): REG[(i, j)] = name
reg('esc', 10, 14, 0, 3); reg('ouro', 0, 3, 0, 2); reg('fosso', 0, 3, 11, 14); reg('atrio', 6, 8, 6, 8)
R = lambda i, j: REG.get((i, j), '')
cx = lambda i: O+i*CELL
def ceilH(i, j): return HA if R(i, j) == 'atrio' else H0
# ---- geometria (por material) ----
G = {}
def add(mat, verts, faces, uvs):
    g = G.setdefault(mat, [[], [], []]); b = len(g[0])
    g[0] += [(x, -z, y) for x, y, z in verts]; g[1] += [tuple(b+k for k in f) for f in faces]; g[2] += uvs
TILE = {'papel': 3.0, 'carpete': 2.0, 'forro': 1.2, 'luz': None, 'carpete_esc': 2.0, 'ouro': 2.0, 'azulejo': 2.0, 'madeira': 1.5, 'metal': 1.0,
        'concreto': 3.0, 'tecido': 1.0, 'rodape': 1.0, 'escuro': 1.0, 'lustre': None}
def quad(mat, p, u, v, uv=None):
    # p canto, u e v lados; a face olha pra u x v
    P = [p, [p[k]+u[k] for k in range(3)], [p[k]+u[k]+v[k] for k in range(3)], [p[k]+v[k] for k in range(3)]]
    if uv is None:
        t = TILE[mat] or 1
        n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]; a = max(range(3), key=lambda k: abs(n[k]))
        ax = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[a]
        uv = [(q[ax[0]]/t, q[ax[1]]/t) for q in P]
    add(mat, P, [(0, 1, 2), (0, 2, 3)], uv)
COL = []
def box(mat, x0, x1, y0, y1, z0, z1, solid=True, top=None):
    X, Y, Z = x1-x0, y1-y0, z1-z0
    quad(mat, [x0, y0, z1], [X, 0, 0], [0, Y, 0]); quad(mat, [x1, y0, z0], [-X, 0, 0], [0, Y, 0])
    quad(mat, [x1, y0, z1], [0, 0, -Z], [0, Y, 0]); quad(mat, [x0, y0, z0], [0, 0, Z], [0, Y, 0])
    quad(top or mat, [x0, y1, z1], [X, 0, 0], [0, 0, -Z]); quad(mat, [x0, y0, z0], [X, 0, 0], [0, 0, Z])
    if solid: COL.append([round(v, 3) for v in (x0, y0, z0, x1, y1, z1)])
# ---- labirinto ----
walls = {}  # aresta -> tipo ('w' parede, None aberto)
for i in range(N):
    for j in range(N):
        if i < N-1: walls[('v', i, j)] = 'w'   # entre (i,j) e (i+1,j)
        if j < N-1: walls[('h', i, j)] = 'w'   # entre (i,j) e (i,j+1)
def edge(a, b):
    (i, j), (k, l) = a, b
    return ('v', min(i, k), j) if j == l else ('h', i, min(j, l))
def nb(i, j):
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= i+di < N and 0 <= j+dj < N: yield (i+di, j+dj)
maze = [(i, j) for i in range(N) for j in range(N) if not R(i, j)]
seen = {maze[0]}; st = [maze[0]]
while st:
    c = st[-1]; opts = [n for n in nb(*c) if not R(*n) and n not in seen]
    if not opts: st.pop(); continue
    n = random.choice(opts); walls[edge(c, n)] = None; seen.add(n); st.append(n)
for e in list(walls):
    a = (e[1], e[2]); b = (e[1]+1, e[2]) if e[0] == 'v' else (e[1], e[2]+1)
    if R(*a) and R(*a) == R(*b): walls[e] = None                         # dentro da sala: aberto
    elif not R(*a) and not R(*b) and walls[e] and random.random() < 0.42: walls[e] = None   # labirinto mais aberto
for name in ('esc', 'ouro', 'fosso', 'atrio'):
    bd = [e for e in walls if walls[e] and ((R(e[1], e[2]) == name) != (R(*((e[1]+1, e[2]) if e[0] == 'v' else (e[1], e[2]+1))) == name))]
    random.shuffle(bd)
    for e in bd[:3]: walls[e] = 'porta'
for e in walls:
    if walls[e] == 'w' and random.random() < 0.22: walls[e] = 'porta'
T = 0.2
def wall_seg(ax, c, a0, a1, y0, y1, mat='papel'):
    if ax == 'x': box(mat, c-T/2, c+T/2, y0, y1, a0, a1)        # parede ao longo de z, em x=c
    else: box(mat, a0, a1, y0, y1, c-T/2, c+T/2)
def rodape(ax, c, a0, a1):
    for s in (-1, 1):
        o = c+s*(T/2+0.01)
        if ax == 'x': box('rodape', o-0.01, o+0.01, 0, 0.1, a0, a1, False)
        else: box('rodape', a0, a1, 0, 0.1, o-0.01, o+0.01, False)
def put_wall(ax, c, a0, a1, kind, h):
    if kind == 'porta':
        m = (a0+a1)/2; w = 0.75
        wall_seg(ax, c, a0, m-w, 0, h); wall_seg(ax, c, m+w, a1, 0, h); wall_seg(ax, c, m-w, m+w, 2.3, h)
        rodape(ax, c, a0, m-w); rodape(ax, c, m+w, a1)
    else: wall_seg(ax, c, a0, a1, 0, h); rodape(ax, c, a0, a1)
for e, k in walls.items():
    if not k: continue
    t, i, j = e
    if t == 'v': a, b = (i, j), (i+1, j); h = max(ceilH(*a), ceilH(*b)); put_wall('x', cx(i+1), cx(j), cx(j+1), k, h)
    else: a, b = (i, j), (i, j+1); h = max(ceilH(*a), ceilH(*b)); put_wall('z', cx(j+1), cx(i), cx(i+1), k, h)
E = O+N*CELL
for ax, c in (('x', O), ('x', E), ('z', O), ('z', E)):
    for i in range(N):
        h = max(ceilH(i, 0 if c == O else N-1), ceilH(0 if c == O else N-1, i))
        put_wall(ax, c, cx(i), cx(i+1), 'w', h)
# ---- chão, teto e luzes ----
FL = {'': 'carpete', 'esc': 'carpete_esc', 'ouro': 'ouro', 'atrio': 'carpete'}
PISCA = []
for i in range(N):
    for j in range(N):
        r = R(i, j); x0, z0 = cx(i), cx(j); h = ceilH(i, j)
        if r != 'fosso': quad(FL[r], [x0, 0, z0+CELL], [CELL, 0, 0], [0, 0, -CELL])
        quad('forro', [x0, h, z0], [CELL, 0, 0], [0, 0, CELL])
        if random.random() < 0.08 and r == '': continue   # umas salas no escuro (dá medo)
        lm = 'luz'
        for (dx, dz) in ((1.0, 1.0), (1.0, 2.6)) if r != 'atrio' else ((0.9, 1.2), (2.3, 1.2), (0.9, 2.5), (2.3, 2.5)):
            p = [x0+dx, h-0.01, z0+dz]; u = [1.2 if r != 'atrio' else 0.9, 0, 0]; v = [0, 0, 0.5]
            if r == '' and random.random() < 0.05: PISCA.append((p, u, v)); continue
            quad(lm, p, u, v, [(0, 0), (1, 0), (1, 1), (0, 1)])
# ---- SALA DOURADA (x -30..-14, z -30..-18) ----
def lining(name, mat, h):
    for e, k in walls.items():
        if not k: continue
        t, i, j = e; a = (i, j); b = (i+1, j) if t == 'v' else (i, j+1)
        ins = a if R(*a) == name else b if R(*b) == name else None
        if not ins or R(*a) == R(*b): continue
        s = 1 if ins == b else -1
        c = cx(i+1) if t == 'v' else cx(j+1); a0, a1 = (cx(j), cx(j+1)) if t == 'v' else (cx(i), cx(i+1))
        segs = [(a0, a1, 0, h)] if k == 'w' else [(a0, (a0+a1)/2-0.75, 0, h), ((a0+a1)/2+0.75, a1, 0, h), ((a0+a1)/2-0.75, (a0+a1)/2+0.75, 2.3, h)]
        for p0, p1, y0, y1 in segs:
            o = c+s*(T/2+0.012)
            if t == 'v': box(mat, o-0.01, o+0.01, y0, y1, p0, p1, False)
            else: box(mat, p0, p1, y0, y1, o-0.01, o+0.01, False)
    # paredes de fora do mapa
    for i in range(N):
        for j in range(N):
            if R(i, j) != name: continue
            for (cond, ax, c, a0, a1, s) in ((i == 0, 'x', O, cx(j), cx(j+1), 1), (i == N-1, 'x', E, cx(j), cx(j+1), -1), (j == 0, 'z', O, cx(i), cx(i+1), 1), (j == N-1, 'z', E, cx(i), cx(i+1), -1)):
                if not cond: continue
                o = c+s*(T/2+0.012)
                if ax == 'x': box(mat, o-0.01, o+0.01, 0, h, a0, a1, False)
                else: box(mat, a0, a1, 0, h, o-0.01, o+0.01, False)
lining('ouro', 'ouro', H0); lining('fosso', 'azulejo', H0)
for (x, z) in ((-26, -26), (-18, -26), (-26, -22), (-18, -22)):
    box('ouro', x-0.3, x+0.3, 0, H0, z-0.3, z+0.3)
    box('ouro', x-0.42, x+0.42, 0, 0.25, z-0.42, z+0.42, False); box('ouro', x-0.42, x+0.42, H0-0.2, H0, z-0.42, z+0.42, False)
# lustre
lx, lz = -22, -24
for k in range(12):
    a = k/12*2*math.pi; x = lx+math.cos(a)*1.1; z = lz+math.sin(a)*1.1
    box('lustre', x-0.07, x+0.07, 2.25, 2.45, z-0.07, z+0.07, False)
box('ouro', lx-1.2, lx+1.2, 2.2, 2.26, lz-1.2, lz+1.2, False); box('ouro', lx-0.04, lx+0.04, 2.26, H0, lz-0.04, lz+0.04, False)
# ---- ESCRITÓRIO (x 10..30, z -30..-14) ----
for z in (-27.0, -22.5, -18.0):
    for x in (13.0, 17.5, 22.0, 26.5):
        box('madeira', x-0.8, x+0.8, 0.72, 0.77, z-0.4, z+0.4)
        for sx in (-0.74, 0.74):
            for sz in (-0.34, 0.34): box('metal', x+sx-0.03, x+sx+0.03, 0, 0.72, z+sz-0.03, z+sz+0.03, False)
        COL.append([x-0.8, 0, z-0.4, x+0.8, 0.77, z+0.4])
        box('tecido', x-0.85, x+0.85, 0, 1.35, z-0.48, z-0.43)                    # divisória
        box('escuro', x-0.32, x+0.32, 0.8, 1.2, z-0.25, z-0.2, False); box('escuro', x-0.05, x+0.05, 0.77, 0.8, z-0.22, z-0.12, False)  # monitor
        box('escuro', x-0.22, x+0.22, 0.77, 0.79, z+0.05, z+0.2, False)            # teclado
        cxh, czh = x+random.uniform(-0.3, 0.3), z+0.75+random.uniform(-0.1, 0.15)   # cadeira
        box('tecido', cxh-0.25, cxh+0.25, 0.45, 0.52, czh-0.25, czh+0.25, False); box('tecido', cxh-0.24, cxh+0.24, 0.52, 1.05, czh+0.2, czh+0.26, False)
        box('metal', cxh-0.025, cxh+0.025, 0.08, 0.45, czh-0.025, czh+0.025, False); box('metal', cxh-0.3, cxh+0.3, 0.02, 0.08, czh-0.03, czh+0.03, False); box('metal', cxh-0.03, cxh+0.03, 0.02, 0.08, czh-0.3, czh+0.3, False)
for k in range(6):   # arquivos de aço
    z = -29.3+k*0.62
    if z > -25: break
    box('metal', 29.1, 29.75, 0, 1.32, z, z+0.58)
    for d in range(4): box('escuro', 29.08, 29.1, 0.12+d*0.32, 0.18+d*0.32, z+0.2, z+0.38, False)
for k in range(4):   # armários de madeira
    x = 11.2+k*1.15
    box('madeira', x, x+1.05, 0, 2.05, -29.88, -29.28); box('escuro', x+0.51, x+0.54, 0.2, 1.9, -29.28, -29.26, False)
box('metal', 27.5, 28.1, 0, 1.15, -15.2, -14.6); box('lustre', 27.6, 28.0, 1.15, 1.55, -15.1, -14.7, False)   # bebedouro
# ---- SALA AFUNDADA (x -30..-14, z 14..30): degraus de azulejo até o fundo ----
fx0, fx1, fz0, fz1 = -30.0, -14.0, 14.0, 30.0
def ring(m, lo, hi, a, b):
    X0, X1, Z0, Z1 = fx0+a, fx1-a, fz0+a, fz1-a; x0, x1, z0, z1 = fx0+b, fx1-b, fz0+b, fz1-b
    box(m, X0, X1, lo, hi, Z0, z0, False); box(m, X0, X1, lo, hi, z1, Z1, False); box(m, X0, x0, lo, hi, z0, z1, False); box(m, x1, X1, lo, hi, z0, z1, False)
ring('azulejo', -2.0, 0.0, 0.0, 1.5)
for k in range(1, 3): ring('azulejo', -2.0, -0.6*k, 1.5+(k-1), 2.5+(k-1))
box('azulejo', fx0+3.5, fx1-3.5, -2.0, -1.8, fz0+3.5, fz1-3.5, False)
box('metal', -22.3, -21.7, -1.8, -1.79, 21.7, 22.3, False)   # ralo
# ---- SALÃO ALTO com rampa até a varanda (x -6..6, z -6..6) ----
def wedge(m, x0, x1, z0, z1, h):
    P = [[x0, 0, z0], [x1, 0, z0], [x1, h, z0], [x0, 0, z1], [x1, 0, z1], [x1, h, z1]]
    L = math.hypot(x1-x0, h)
    add(m, [P[0], P[3], P[5], P[2]], [(0, 1, 2), (0, 2, 3)], [(0, 0), (0, (z1-z0)/2), (L/2, (z1-z0)/2), (L/2, 0)])
    add(m, [P[0], P[2], P[1]], [(0, 1, 2)], [(0, 0), ((x1-x0)/3, h/3), ((x1-x0)/3, 0)])
    add(m, [P[3], P[4], P[5]], [(0, 1, 2)], [(0, 0), ((x1-x0)/3, 0), ((x1-x0)/3, h/3)])
wedge('carpete', -5.0, 3.0, 3.2, 5.8, 3.0)
box('concreto', 3.0, 5.9, 0, 3.0, -5.9, 5.8, True, top='carpete')
for z in [-5.6+k*1.0 for k in range(9)]: box('metal', 2.96, 3.04, 3.0, 4.0, z-0.03, z+0.03, False)
box('metal', 2.94, 3.06, 3.95, 4.02, -5.9, 3.2); box('metal', 2.94, 3.06, 3.0, 3.95, 3.15, 3.2, False)
for x in [-4.5+k*1.0 for k in range(8)]:
    y = 3.0*(x+5)/8; box('metal', x-0.03, x+0.03, y, y+1.0, 3.17, 3.23, False)
# coluna grande no meio do salão
box('concreto', -1.0, 0.0, 0, HA, -3.0, -2.0)
# ---- pilastras soltas no labirinto ----
SPAWN = (0.0, 16.0)
for (i, j) in maze:
    if random.random() < 0.14 and abs(cx(i)+2-SPAWN[0])+abs(cx(j)+2-SPAWN[1]) > 6:
        x, z = cx(i)+2, cx(j)+2; box('papel', x-0.35, x+0.35, 0, H0, z-0.35, z+0.35); box('rodape', x-0.37, x+0.37, 0, 0.1, z-0.37, z+0.37, False)
# ---- monta os objetos e materiais ----
IMG = {}
def img(n):
    if n not in IMG: IMG[n] = bpy.data.images.load(os.path.join(OUT, n+'.png'))
    return IMG[n]
def material(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    rough = {'ouro': 0.28, 'metal': 0.35, 'azulejo': 0.2, 'madeira': 0.55, 'lustre': 0.1}.get(n, 0.9)
    metal = {'ouro': 0.55, 'metal': 0.4}.get(n, 0.0)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if n == 'escuro': b.inputs['Base Color'].default_value = (0.02, 0.022, 0.025, 1); b.inputs['Roughness'].default_value = 0.4; return m
    if n == 'lustre':
        b.inputs['Base Color'].default_value = (1, 0.92, 0.7, 1); b.inputs['Emission Color'].default_value = (1, 0.85, 0.55, 1); b.inputs['Emission Strength'].default_value = 1.0; return m
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(n); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if n == 'luz': nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
    return m
def build(name, mat, g):
    me = bpy.data.meshes.new(name); me.from_pydata(g[0], [], g[1]); me.update()
    uvl = me.uv_layers.new(name='UV')
    k = 0
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index; uvl.data[li].uv = g[2][vi]
    me.materials.append(material(mat)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
for mat, g in G.items(): build('BR_'+mat, mat, g)
if PISCA:
    gp = [[], [], []]; Gs = G; G = {}
    for p, u, v in PISCA: quad('luz', p, u, v, [(0, 0), (1, 0), (1, 1), (0, 1)])
    build('Piscando', 'luz', G['luz']); G = Gs
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'backrooms.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'backrooms.glb'), export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_apply=True)
json.dump({'b': COL, 'spawn': SPAWN, 'pisca': len(PISCA)}, open(os.path.join(OUT, 'col.json'), 'w'))
print('tris', sum(len(g[1]) for g in G.values()), 'col', len(COL), 'mats', list(G))
