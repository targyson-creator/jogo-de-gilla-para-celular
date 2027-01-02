# SALAS AMARELAS refeitas no Blender: mesma planta do jogo, peças realistas.
# Lê s_lay.json (planta tirada do jogo) e gera refeito/s.js (GLB + luz assada + lista do que esconder)
import sys, json, math, random, base64, os
sys.path.insert(0, '/tmp/claude-0/s/930830437848/scratchpad/kit')
import kit
from kit import box, cyl, sph, tor, quad, floor, ceil, box_m, cyl_m, tor_m, plane_m, leaf, mdef, frame
RM = '/tmp/claude-0/s/930830437848/scratchpad/rm/'
L = json.load(open(RM + 's_lay.json'))
random.seed(5)
kit.reset()
kit.ARCH.update(['papel','papel_festa','papel_escuro','azulejo_b','concreto','rodape','carpete','forro','forro_esc','pastilha','vinil','asfalto','chao_esc','faixa','pedra'])
N, C, SO, HT = 23, 4.4, 6, 3.3
HALF = N*C/2
cx = lambda i: -HALF+C*(i+0.5)
SZ = {'pool': [1, 1, 4, 4], 'dark': [18, 1, 21, 4], 'party': [1, 18, 4, 21], 'gar': [18, 18, 21, 21]}
def zr(k): a, b, c, d = SZ[k]; return [-HALF+C*a, -HALF+C*(c+1), -HALF+C*b, -HALF+C*(d+1)]
def zone_of(x, z):
    for k in SZ:
        x0, x1, z0, z1 = zr(k)
        if x0-0.2 <= x <= x1+0.2 and z0-0.2 <= z <= z1+0.2: return k
    return ''
# ---------- materiais ----------
mdef('papel', 'papel', 2.2); mdef('papel_festa', 'papel_festa', 2.0); mdef('papel_escuro', 'papel_escuro', 2.2)
mdef('azulejo_b', 'azulejo_b', 1.2, rough=0.25); mdef('concreto', 'concreto', 3.0)
mdef('rodape', 'madeira', 1.0, color=(0.75, 0.62, 0.45), rough=0.5)
mdef('carpete', 'carpete', 2.0); mdef('forro', 'forro', 1.2); mdef('forro_esc', 'forro', 1.2, color=(0.4, 0.38, 0.33))
mdef('luz', 'luz', 1.0, emit=14.0, keepuv=True, bake=False); mdef('aluminio', 'inox', 0.5, rough=0.35, metal=0.6)
mdef('pastilha', 'pastilha', 1.0, rough=0.2); mdef('vinil', 'vinil', 2.0, rough=0.45); mdef('asfalto', 'asfalto', 4.0)
mdef('chao_esc', 'concreto', 3.0, color=(0.45, 0.42, 0.36))
mdef('madeira', 'madeira', 1.2, rough=0.45); mdef('madeira_esc', 'madeira', 1.2, color=(0.5, 0.38, 0.3), rough=0.45)
mdef('metal', 'metal', 0.6, rough=0.35, metal=0.5); mdef('inox', 'inox', 0.5, rough=0.25, metal=0.8)
mdef('preto', None, color=(0.04, 0.04, 0.045), rough=0.35)
mdef('tela', 'tela', 1.0, emit=0.6, keepuv=True, bake=False, rough=0.1)
mdef('sofa', 'trama', 0.6, color=(0.52, 0.42, 0.66)); mdef('sofa2', 'trama', 0.6, color=(0.37, 0.56, 0.42))
mdef('divisoria', 'trama', 0.6, color=(0.55, 0.6, 0.68))
mdef('caixote', 'caixote', 1.0); mdef('caixote_esc', 'caixote', 1.0, color=(0.7, 0.58, 0.45))
mdef('terracota', 'terracota', 0.5, rough=0.7); mdef('terra', 'concreto', 0.5, color=(0.32, 0.22, 0.14))
mdef('folha', 'folha', 0.4, rough=0.55); mdef('caule', None, color=(0.3, 0.42, 0.18))
mdef('branco', None, color=(0.93, 0.93, 0.9), rough=0.4); mdef('quadro', None, color=(0.97, 0.97, 0.98), rough=0.15)
mdef('vend', None, color=(0.78, 0.12, 0.1), rough=0.3, spec=0.6); mdef('vidro', None, color=(0.6, 0.75, 0.8), rough=0.05, alpha=0.28, bake=False)
mdef('latas', 'latas', 1.0, keepuv=True, rough=0.3, metal=0.3)
mdef('pedra', 'concreto', 1.0, color=(0.92, 0.9, 0.84), rough=0.6)
mdef('boia', None, color=(0.9, 0.18, 0.14), rough=0.4)
mdef('toalha0', 'trama', 0.5, color=(1.0, 0.44, 0.71)); mdef('toalha1', 'trama', 0.5, color=(0.3, 0.56, 0.84))
mdef('toalha2', 'trama', 0.5, color=(0.96, 0.64, 0.38)); mdef('toalha3', 'trama', 0.5, color=(0.16, 0.62, 0.56))
mdef('lona_v', 'trama', 0.8, color=(0.95, 0.3, 0.3)); mdef('lona_a', 'trama', 0.8, color=(0.3, 0.55, 0.85))
mdef('toalha_mesa', 'trama', 0.6, color=(1, 1, 1))
mdef('bolo_rosa', None, color=(1.0, 0.72, 0.85), rough=0.6); mdef('bolo_creme', None, color=(1.0, 0.96, 0.88), rough=0.6)
mdef('vela', None, color=(0.9, 0.9, 0.95), rough=0.5)
for i, c in enumerate([(1, 0.35, 0.54), (0.3, 0.56, 0.84), (0.37, 0.88, 0.48)]): mdef('presente%d' % i, None, color=c, rough=0.35)
mdef('fita', None, color=(0.98, 0.85, 0.35), rough=0.3, metal=0.3)
mdef('faixa', None, color=(0.95, 0.78, 0.15), rough=0.5); mdef('tinta', None, color=(0.95, 0.82, 0.29), rough=0.6)
mdef('cone', None, color=(1.0, 0.45, 0.08), rough=0.5); mdef('borracha', None, color=(0.05, 0.05, 0.05), rough=0.8)
for i, c in enumerate([(0.86, 0.2, 0.25), (0.28, 0.52, 0.82), (0.93, 0.74, 0.27)]): mdef('carro%d' % i, None, color=c, rough=0.18, spec=0.9)
mdef('vidro_carro', None, color=(0.08, 0.1, 0.12), rough=0.05, spec=1.0); mdef('lanterna', None, color=(0.8, 0.05, 0.05), emit=0.5, rough=0.2)
mdef('saida', 'saida', 1.0, emit=2.0, keepuv=True, bake=False); mdef('grade', 'grade', 1.0, keepuv=True, metal=0.3)
mdef('moldura', None, color=(0.85, 0.68, 0.36), rough=0.3, metal=0.8)
done = set()   # uuid das malhas do jogo que foram refeitas (o jogo esconde)
MS = {m['u']: m for m in L['ms']}
WALLS = {'wall': 'papel', 'pil': 'papel', 'poolW': 'azulejo_b', 'darkW': 'papel_escuro', 'partyW': 'papel_festa', 'garW': 'concreto'}
# ---------- paredes, pilares e rodapé ----------
for b in L['bx']:
    if b['m'] in WALLS and b['vis']:
        x, y, z, w, h, d = b['p']; mat = WALLS[b['m']]
        box(mat, x, y, z, w, h, d)
        rb = 'rodape' if b['m'] != 'garW' else 'faixa'
        box(rb, x, 0, z, w+0.03, 0.12 if rb == 'rodape' else 0.35, d+0.03, bev=0.005)
        box('rodape', x, h-0.05, z, w+0.02, 0.05, d+0.02) if b['m'] != 'garW' else None
for m in L['ms']:
    if m['t'] == 'BufferGeometry' and m['mat'] in list(WALLS)+['base']: done.add(m['u'])
    if m['t'] == 'BoxGeometry' and m['mat'] == 'base': done.add(m['u'])
for b in L['bx']:
    if b['mesh'] and b['m'] in WALLS: done.add(b['mesh'])
# ---------- pisos e tetos ----------
FLOORS = {'pool': 'azulejo_b', 'dark': 'chao_esc', 'party': 'vinil', 'gar': 'asfalto'}
# o carpete geral tem buracos onde ficam as salas temáticas (pra não brigar)
xs = sorted({-HALF, HALF}|{v for k in SZ for v in zr(k)[:2]}); zs = sorted({-HALF, HALF}|{v for k in SZ for v in zr(k)[2:]})
for i in range(len(xs)-1):
    for j in range(len(zs)-1):
        mx, mz = (xs[i]+xs[i+1])/2, (zs[j]+zs[j+1])/2; k = zone_of(mx, mz)
        floor(FLOORS.get(k, 'carpete'), xs[i], xs[i+1], zs[j], zs[j+1])
        ceil('forro_esc' if k == 'dark' else 'forro', xs[i], xs[i+1], zs[j], zs[j+1], HT)
for m in L['ms']:
    if m['t'] == 'PlaneGeometry' and not m['basic'] and abs(m['mw'][13]) < 0.05 and m['pa'] and m['pa']['width'] > 8:  # pisos
        done.add(m['u'])
        if zone_of(m['mw'][12], m['mw'][14]) == 'pool' and m['pa']['width'] < 12:  # fundo da piscina
            w_, h_ = m['pa']['width'], m['pa']['height']; x_, z_ = m['mw'][12], m['mw'][14]
            floor('pastilha', x_-w_/2, x_+w_/2, z_-h_/2, z_+h_/2, 0.015)
    if m['t'] == 'PlaneGeometry' and not m['basic'] and abs(m['mw'][13]-HT) < 0.05: done.add(m['u'])  # tetos
    if m['t'] == 'PlaneGeometry' and m['mat'] in ('poolW', 'darkW', 'partyW', 'garW'):  # forro das paredes de fora
        plane_m(WALLS[m['mat']], m['mw'], m['pa']['width'], m['pa']['height']); done.add(m['u'])
# ---------- luminárias do teto ----------
def painel(x, z, rot=False):
    w, d = (0.5, 1.2) if rot else (1.2, 0.5)
    box('aluminio', x, HT-0.035, z, w+0.08, 0.035, d+0.08)
    quad('luz', (x-w/2, HT-0.037, z-d/2), (w, 0, 0), (0, 0, d), [(0, 0), (1, 0), (1, 1), (0, 1)])
for m in L['ms']:
    if m.get('inst') and m['mat'] == 'lamp':
        for e in m['inst']: painel(e[12], e[14])
        done.add(m['u'])
    elif m.get('inst') and m['t'] == 'PlaneGeometry' and not m['tr'] and abs(m['inst'][0][13]-(HT-0.012)) < 0.05:  # grades de ventilação
        for e in m['inst']:
            x, z = e[12], e[14]; box('aluminio', x, HT-0.03, z, 0.64, 0.03, 0.64)
            quad('grade', (x-0.3, HT-0.032, z-0.3), (0.6, 0, 0), (0, 0, 0.6), [(0, 0), (1, 0), (1, 1), (0, 1)])
        done.add(m['u'])
# ---------- móveis (pelas caixas do jogo) ----------
def mesa(x, z, w, h, d, top='madeira'):
    t = 0.045; box(top, x, h-t, z, w, t, d, bev=0.012)
    ix, iz = w/2-0.07, d/2-0.07
    for sx in (-1, 1):
        for sz in (-1, 1): cyl('metal', x+sx*ix, 0, z+sz*iz, 0.025, h-t, 10)
    if h > 0.6:
        if w >= d: box('metal', x, 0.35, z+d/2-0.08, w-0.2, 0.3, 0.015)
        else: box('metal', x+w/2-0.08, 0.35, z, 0.015, 0.3, d-0.2)
def monitor(x, y, z, w, h, d):
    cyl('preto', x, y, z, 0.09, 0.012, 16); cyl('preto', x, y, z, 0.02, 0.12, 8)
    box('preto', x, y+0.1, z, 0.52, 0.32, 0.03, bev=0.008)
    quad('tela', (x-0.24, y+0.12, z+0.0155), (0.48, 0, 0), (0, 0.28, 0), [(0, 0), (1, 0), (1, 1), (0, 1)])
    box('preto', x, y, z+0.25, 0.42, 0.018, 0.14, bev=0.004)   # teclado
def armario(x, y, z, w, h, d):
    box('madeira_esc', x, y, z, w, h, d, bev=0.015)
    box('madeira', x, y+h-0.03, z, w+0.04, 0.03, d+0.04, bev=0.008)
    n = max(1, round(max(w, d)/0.8))
    for k in range(n):  # portinhas
        if w >= d: px = x-w/2+(k+0.5)*w/n; box('madeira_esc', px, y+0.08, z+d/2, w/n-0.03, h-0.16, 0.015, bev=0.004); cyl('inox', px+0.15, y+h/2, z+d/2+0.015, 0.012, 0.03, 8, rx=math.pi/2)
        else: pz = z-d/2+(k+0.5)*d/n; box('madeira_esc', x+w/2, y+0.08, pz, 0.015, h-0.16, d/n-0.03, bev=0.004)
def sofa_peca(x, y, z, w, h, d, mat):
    if y < 0.1:   # assento
        box('madeira_esc', x, 0, z, w-0.1, 0.08, d-0.1)
        box(mat, x, 0.08, z, w, 0.2, d, bev=0.04)
        n = max(1, round(max(w, d)/0.7))
        for k in range(n):
            if w >= d: box(mat, x-w/2+(k+0.5)*w/n, 0.28, z, w/n-0.02, 0.17, d-0.06, bev=0.07, seg=3)
            else: box(mat, x, 0.28, z-d/2+(k+0.5)*d/n, w-0.06, 0.17, d/n-0.02, bev=0.07, seg=3)
        if w >= d:
            for s in (-1, 1): box(mat, x+s*(w/2-0.09), 0.08, z, 0.18, 0.55, d, bev=0.07, seg=3)
        else:
            for s in (-1, 1): box(mat, x, 0.08, z+s*(d/2-0.09), w, 0.55, 0.18, bev=0.07, seg=3)
    else:        # encosto
        box(mat, x, 0.28, z, w, h+0.2, d, bev=0.08, seg=3)
def planta(x, z, y=0.5):
    cyl('terracota', x, 0, z, 0.19, y, 20, r2=0.25); tor('terracota', x, y, z, 0.24, 0.025, 24, 6, rx=math.pi/2)
    cyl('terra', x, y-0.06, z, 0.23, 0.02, 20)
    for k in range(16):
        a = k*2.4+random.random()*0.4; L_ = 0.45+random.random()*0.35
        leaf('folha', x+math.cos(a)*0.03, y-0.05+random.random()*0.15, z+math.sin(a)*0.03, a, L_, 0.11+random.random()*0.05, droop=0.5+random.random()*0.3, tilt=0.35+random.random()*0.5)
    for k in range(5): cyl('caule', x+random.uniform(-0.05, 0.05), y-0.05, z+random.uniform(-0.05, 0.05), 0.012, 0.35+random.random()*0.2, 6)
def caixote(x, y, z, w, h, d):
    box('caixote', x, y, z, w-0.02, h-0.02, d-0.02)
    t = 0.07
    for sy in (y, y+h-t):  # aros de cima e de baixo
        box('caixote_esc', x, sy, z-d/2+t/2, w, t, t); box('caixote_esc', x, sy, z+d/2-t/2, w, t, t)
        box('caixote_esc', x-w/2+t/2, sy, z, t, t, d); box('caixote_esc', x+w/2-t/2, sy, z, t, t, d)
    for sx in (-1, 1):
        for sz in (-1, 1): box('caixote_esc', x+sx*(w/2-t/2), y, z+sz*(d/2-t/2), t, h, t)
def maquina(x, y, z, w, h, d, front):   # front: (fx,fz) direção da frente
    box('vend', x, y, z, w, h, d, bev=0.03)
    fx, fz = front
    # vidro com latinhas atrás (a frente da máquina fica em x+fx*w/2)
    gw, gh = 0.62, 1.2; px = x+fx*(w/2); gz0 = z-0.2
    box('preto', px+fx*0.004, y+0.45, gz0, 0.008, 1.32, gw+0.04)
    for row in range(6):
        for col in range(5):
            yy = y+0.55+row*0.2; zz = gz0-gw/2+0.07+col*0.12; u = (row*5+col) % 8
            bm = cyl('latas', px+fx*0.045, yy, zz, 0.028, 0.11, 10)
            L_ = bm.loops.layers.uv.new('UVMap')
            for f in bm.faces:
                for lp in f.loops: lp[L_].uv = ((u+0.5)/8, 0.7 if lp.vert.co.z > yy+0.05 else 0.3)
    for s_ in (-1, 1): box('vend', px+fx*0.045, y+0.45, gz0+s_*(gw/2+0.03), 0.09, 1.32, 0.04)
    box('vend', px+fx*0.045, y+1.75, gz0, 0.09, 0.04, gw+0.1); box('vend', px+fx*0.045, y+0.43, gz0, 0.09, 0.04, gw+0.1)
    quad('vidro', (px+fx*0.09, y+0.47, gz0-gw/2), (0, 0, gw), (0, 1.28, 0))
    # painel de moedas e botões
    box('preto', px+fx*0.01, y+1.05, z+0.32, 0.02, 0.5, 0.22)
    for k in range(4): box('inox', px+fx*0.025, y+1.12+k*0.08, z+0.32, 0.015, 0.05, 0.12, bev=0.005)
    box('preto', px+fx*0.015, y+0.15, gz0, 0.03, 0.22, gw, bev=0.01)   # portinha de pegar
def espreguicadeira(x, z, w, h, d):
    for sx in (-1, 1):
        for sz in (-1, 1): cyl('inox', x+sx*(w/2-0.1), 0, z+sz*(d/2-0.06), 0.018, h-0.03, 8)
    for k in range(9): box('branco', x-w/2+0.05+k*(w-0.1)/9+0.05, h-0.04, z, 0.08, 0.03, d-0.04, bev=0.01)
    box('inox', x, h-0.06, z-d/2+0.02, w, 0.025, 0.025); box('inox', x, h-0.06, z+d/2-0.02, w, 0.025, 0.025)
handled_boxes = {'desk', 'dark', 'metal', 'white', 'sofa', 'sofa2', 'pot', 'crate', 'vend', 'poolRim', 'gift0', 'gift1', 'gift2'}
for b in L['bx']:
    if not b['vis'] or b['m'] not in handled_boxes: continue
    x, y, z, w, h, d = b['p']; m = b['m']; zo = zone_of(x, z)
    if m == 'desk': mesa(x, z, w, h, d)
    elif m == 'dark':
        if w < 0.6 and h < 0.5: monitor(x, y, z, w, h, d)
        elif h > 1.0: box('preto', x, y, z, w, h, d, bev=0.02)
        else: armario(x, y, z, w, h, d)
    elif m == 'metal':
        if h > 1: box('divisoria', x, y+0.05, z, w-0.06, h-0.08, d-0.02, bev=0.01); box('aluminio', x, y+h-0.03, z, w, 0.03, d+0.01); box('aluminio', x-w/2+0.015, y, z, 0.03, h, d+0.01); box('aluminio', x+w/2-0.015, y, z, 0.03, h, d+0.01)
        else: box('metal', x, y, z, w, 0.04, d, bev=0.005); [box('metal', x, y-0.25, z+k, w*0.9, 0.25, 0.04) for k in (-1.5, 0, 1.5)]
    elif m == 'white':
        if zo == 'pool': espreguicadeira(x, z, w, h, d)
        elif h > 1: box('aluminio', x, y, z, w, h, d, bev=0.01); quad('quadro', (x-w/2+0.03, y+0.03, z-d/2-0.002), (w-0.06, 0, 0), (0, h-0.06, 0)) if False else box('quadro', x, y+0.03, z, w-0.06, h-0.06, d+0.004)
        else: box('branco', x, y, z, w, h, d, bev=0.05, seg=3)
    elif m in ('sofa', 'sofa2'): sofa_peca(x, y, z, w, h, d, m)
    elif m == 'pot': planta(x, z)
    elif m == 'crate': caixote(x, y, z, w, h, d)
    elif m == 'vend': maquina(x, y, z, w, h, d, (-1, 0))
    elif m == 'poolRim':
        box('azulejo_b', x, 0, z, w, h-0.05, d); box('pedra', x, h-0.06, z, w+0.08, 0.07, d+0.08, bev=0.025)
    elif m.startswith('gift'):
        i = int(m[-1]); box('presente%d' % i, x, y, z, w, h, d, bev=0.012)
        box('fita', x, y, z, w+0.01, h+0.01, 0.07); box('fita', x, y, z, 0.07, h+0.01, d+0.01)
        tor('fita', x-0.06, y+h+0.05, z, 0.06, 0.018, 16, 6, ry=0.3); tor('fita', x+0.06, y+h+0.05, z, 0.06, 0.018, 16, 6, ry=-0.3)
    if b['mesh']: done.add(b['mesh'])
for m in L['ms']:  # a planta (icosaedro) e as cadeiras de trás da espreguiçadeira
    if m['mat'] == 'plant' or (m['t'] == 'IcosahedronGeometry'): done.add(m['u'])
# ---------- outras malhas do jogo (pelo tipo e cor) ----------
def pos(m): e = m['mw']; return e[12], e[13], e[14]
for m in L['ms']:
    if not m['st'] or m['u'] in done or m['tr'] or m['sh']: continue
    t, c, e = m['t'], m['c'], m['mw']; x, y, z = pos(m); pa = m['pa'] or {}; zo = zone_of(x, z)
    if t == 'BoxGeometry' and c == 'efe9d8' and zo == 'pool':   # encosto da espreguiçadeira
        box_m('branco', e, pa['width'], pa['height'], pa['depth'], bev=0.02); done.add(m['u'])
    elif t == 'TorusGeometry' and m['mat'] == 'metal':   # escadinha
        tor_m('inox', e, pa['radius'], pa['tube']*0.8, pa['arc'], 20, 8); done.add(m['u'])
    elif t == 'TorusGeometry' and c == 'ff4a3a':
        tor_m('boia', e, pa['radius'], pa['tube'], seg=32, seg2=12); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'efe9d8' and abs(y-1.6) < 0.5:   # faixas brancas da boia
        box_m('branco', e, pa['width'], pa['height']*1.02, pa['depth'], bev=0.01); done.add(m['u'])
    elif t == 'PlaneGeometry' and c in ('ff6fb5', '4d8fd6', 'f4a261', '2a9d8f') and zo == 'pool':
        k = ['ff6fb5', '4d8fd6', 'f4a261', '2a9d8f'].index(c); box_m('toalha%d' % k, e, pa['width'], pa['height'], 0.015, bev=0.005); done.add(m['u'])
    elif t == 'CylinderGeometry' and m['mat'] == 'metal':   # cabo do guarda-sol
        cyl_m('inox', e, pa['radiusTop']*0.8, pa['radiusBottom']*0.8, pa['height'], 10); done.add(m['u'])
    elif t == 'ConeGeometry' and c in ('ff5a5a', '4d8fd6'):   # guarda-sol com varetas
        mat = 'lona_v' if c == 'ff5a5a' else 'lona_a'; R, H = pa['radius'], pa['height']
        cyl(mat, x, y-H/2, z, R, H, 12, r2=0.02, caps=False)
        for k in range(8):
            a = k*math.pi/4; leafless = [(x, y+H/2, z), (x+math.cos(a)*R, y-H/2, z+math.sin(a)*R)]
            cyl('inox', x+math.cos(a)*R/2, y-0.02, z+math.sin(a)*R/2, 0.008, math.hypot(R, H), 4, rz=0, rx=0, ry=0) if False else None
        done.add(m['u'])
    elif t == 'ConeGeometry' and c == 'ff7a1a':   # cone de trânsito
        cyl('borracha', x, 0, z, 0.2, 0.03, 4, ry=math.pi/4); cyl('cone', x, 0.03, z, 0.17, 0.52, 20, r2=0.03)
        cyl('branco', x, 0.24, z, 0.115, 0.08, 20, r2=0.098); done.add(m['u'])
    elif t == 'CylinderGeometry' and c == 'ffffff' and zo == 'gar': done.add(m['u'])
    elif t == 'PlaneGeometry' and m['basic'] and c == 'f2d24b':   # faixa pintada no chão
        plane_m('tinta', e, pa['width'], pa['height']); done.add(m['u'])
    elif t == 'PlaneGeometry' and m['mat'] == 'exit':   # placa de SAÍDA
        frame(e); box('branco', 0, -0.2, -0.05, 1.08, 0.4, 0.08, bev=0.01); quad('saida', (-0.5, -0.17, 0.004), (1, 0, 0), (0, 0.34, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]); frame(); done.add(m['u'])
    elif t == 'PlaneGeometry' and m['mat'] == 'glass' and zo != 'gar':
        w_, h_ = pa['width'], pa['height']
        if w_ > 1.5: frame(e); box('preto', 0, -h_/2-0.06, -0.03, w_+0.12, h_+0.12, 0.04, bev=0.01); quad('tela', (-w_/2, -h_/2, 0.002), (w_, 0, 0), (0, h_, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]); frame()
        done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'd8c08a':   # moldura do espelho
        box_m('moldura', e, pa['width']+0.02, pa['height'], pa['depth']+0.02, bev=0.02); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'ffffff' and abs(y-0.76) < 0.03:   # toalha da mesa da festa
        w_, d_ = pa['width'], pa['depth']; box('toalha_mesa', x, 0.755, z, w_, 0.015, d_)
        for s in (-1, 1): box('toalha_mesa', x, 0.5, z+s*d_/2, w_, 0.27, 0.01); box('toalha_mesa', x+s*w_/2, 0.5, z, 0.01, 0.27, d_)
        done.add(m['u'])
    elif t == 'CylinderGeometry' and c in ('ffb8d9', 'fff6e0'):   # bolo
        mat = 'bolo_rosa' if c == 'ffb8d9' else 'bolo_creme'; R, H = pa['radiusTop'], pa['height']
        cyl(mat, x, y-H/2, z, R, H, 40); tor('bolo_creme' if mat == 'bolo_rosa' else 'bolo_rosa', x, y+H/2-0.01, z, R-0.01, 0.025, 40, 6, rx=math.pi/2)
        for k in range(int(R*40)): a = k/(R*40)*2*math.pi; sph('bolo_creme', x+math.cos(a)*R, y-H/2+0.02, z+math.sin(a)*R, 0.022, seg=8)
        done.add(m['u'])
    elif t == 'CylinderGeometry' and zo == 'party' and pa.get('height', 1) < 0.2:   # velinhas
        cyl('vela', x, y-0.06, z, 0.013, 0.12, 8); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'ffffff' and zo == 'party': done.add(m['u'])   # fitas dos presentes (já feitas)
    elif t == 'PlaneGeometry' and c in ('3a3322', '2a261c'): done.add(m['u'])
# ---------- carros do estacionamento (a carroceria; o farol do jogo continua) ----------
CARC = {'e63946': 'carro0', '4d8fd6': 'carro1', 'f2c14e': 'carro2'}
for m in L['ms']:
    if m['t'] == 'BoxGeometry' and m['c'] in CARC and abs(m['pa']['width']-1.8) < 0.01 and zone_of(*pos(m)[::2]) == 'gar':
        e = m['mw']; mat = CARC[m['c']]; frame(e)   # origem = centro da carroceria (y 0.55 do carro)
        Y = -0.55
        box(mat, 0, Y+0.3, 0, 1.78, 0.5, 3.9, bev=0.12, seg=3)
        box(mat, 0, Y+0.78, -0.2, 1.6, 0.08, 2.0, bev=0.04)
        # cabine afunilada
        kit.mesh_raw('vidro_carro', [(-0.78, Y+0.84, 0.75), (0.78, Y+0.84, 0.75), (0.78, Y+0.84, -1.2), (-0.78, Y+0.84, -1.2), (-0.62, Y+1.32, 0.2), (0.62, Y+1.32, 0.2), (0.62, Y+1.32, -0.95), (-0.62, Y+1.32, -0.95)],
                     [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        box(mat, 0, Y+1.32, -0.37, 1.26, 0.05, 1.17, bev=0.02)
        for wx, wz in [(-0.85, 1.15), (0.85, 1.15), (-0.85, -1.15), (0.85, -1.15)]:
            cyl('borracha', wx, Y+0.34, wz, 0.34, 0.24, 24, rz=math.pi/2) if False else None
            kit.frame(e); cyl('borracha', wx-0.12, Y+0.34, wz, 0.34, 0.24, 24, rz=-math.pi/2)
            cyl('inox', wx+(0.125 if wx > 0 else -0.125)-0.005*(1 if wx > 0 else -1), Y+0.34, wz, 0.2, 0.01, 16, rz=-math.pi/2)
        box('preto', 0, Y+0.18, 1.96, 1.7, 0.22, 0.08, bev=0.03); box('preto', 0, Y+0.18, -1.96, 1.7, 0.22, 0.08, bev=0.03)
        for s in (-1, 1): box('lanterna', s*0.62, Y+0.52, -1.94, 0.35, 0.12, 0.04, bev=0.01)
        frame()
        root = m['root']
        for q in L['ms']:
            if q['root'] == root and q['c'] != 'fff6c0': done.add(q['u'])
# ---------- monta, assa a luz e salva ----------
objs = kit.build()
lm = kit.bake_lm(objs, res=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 2048, spp=int(sys.argv[sys.argv.index('--')+2]) if '--' in sys.argv else 48,
                 sky=(0.08, 0.075, 0.05), gnd=(0.03, 0.025, 0.015), target=0.9, name='s_lm')
kit.export(RM+'s_re.glb')
hide = [MS[u]['k'] for u in done if u in MS and MS[u]['k']]
left = [(m['t'], m['mat'] or m['c']) for m in L['ms'] if m['st'] and m['u'] not in done and not m['tr'] and not m['sh']]
import collections; print('sobrou (fica do jogo):', collections.Counter(left).most_common(30))
out = {'glb': base64.b64encode(open(RM+'s_re.glb', 'rb').read()).decode(), 'lm': 'data:image/jpeg;base64,'+base64.b64encode(lm).decode(), 'hide': hide}
os.makedirs('/home/user/jogo-de-gilla-para-celular/gatolandia/refeito', exist_ok=True)
open('/home/user/jogo-de-gilla-para-celular/gatolandia/refeito/s.js', 'w').write('window.RW_s='+json.dumps(out, separators=(',', ':'))+';')
print('pronto: esconde', len(hide), 'glb KB', os.path.getsize(RM+'s_re.glb')//1024, 'luz KB', len(lm)//1024)
