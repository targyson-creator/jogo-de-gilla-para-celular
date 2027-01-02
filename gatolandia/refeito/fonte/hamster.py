# CAIXA DE HAMSTER refeita no Blender: mesma gaiola do jogo, peças realistas.
# Lê h_lay.json e gera refeito/h.js (GLB + luz assada + lista do que esconder)
import sys, json, math, random, base64, os, collections
sys.path.insert(0, '/tmp/claude-0/s/930830437848/scratchpad/kit')
import kit
from kit import box, cyl, sph, tor, quad, floor, box_m, cyl_m, tor_m, plane_m, mdef, frame
RM = '/tmp/claude-0/s/930830437848/scratchpad/rm/'
L = json.load(open(RM + 'h_lay.json'))
random.seed(9)
kit.reset()
HALF, HT = 16, 14.6
HF = [0, 3.6, 7.2, 10.8]
A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
RES = int(A[0]) if A else 2048; SPP = int(A[1]) if len(A) > 1 else 48
# ---------- materiais ----------
kit.ARCH.update(['serragem', 'pl_pink', 'pl_yel', 'pl_grn', 'pl_blu', 'pl_wht', 'pl_org', 'pl_pur', 'casinha', 'casinha_esc', 'telha', 'parede', 'rodape'])
PL = {'pink': (1.0, 0.56, 0.72), 'yel': (1.0, 0.84, 0.37), 'grn': (0.5, 0.86, 0.55), 'blu': (0.42, 0.76, 1.0), 'pur': (0.71, 0.55, 1.0),
      'org': (1.0, 0.68, 0.36), 'wht': (0.97, 0.95, 0.92), 'red': (1.0, 0.36, 0.36)}
for k, c in PL.items(): mdef('pl_'+k, 'plastico', 1.0, color=c, rough=0.22, spec=0.6)
mdef('cromo', 'inox', 0.5, color=(0.85, 0.87, 0.9), rough=0.3, metal=0.35); mdef('serragem', 'serragem', 1.6, rough=0.9)
mdef('lasca', 'serragem', 0.5, color=(1.0, 0.95, 0.85), rough=0.85)
mdef('mesa', 'madeira', 3.0, rough=0.35); mdef('parede', 'tinta_parede', 4.0, color=(0.81, 0.89, 0.85))
mdef('rodape', 'plastico', 1.0, color=(0.97, 0.97, 0.95), rough=0.4); mdef('ceu', 'ceu', 1.0, emit=1.6, keepuv=True, bake=False)
mdef('cortina', 'trama', 1.5, color=(0.98, 0.9, 0.62))
mdef('casinha', 'caixote', 0.8, color=(1.0, 0.9, 0.55), rough=0.6); mdef('casinha_esc', 'caixote', 0.8, color=(0.8, 0.62, 0.35), rough=0.6)
mdef('telha', 'telha', 0.6, color=(0.95, 0.36, 0.32), rough=0.5)
mdef('ceramica', None, color=(1.0, 0.62, 0.3), rough=0.15, spec=0.7); mdef('ceramica_in', None, color=(0.98, 0.95, 0.9), rough=0.2)
mdef('preto', None, color=(0.06, 0.06, 0.07), rough=0.35); mdef('grelha', 'inox', 0.3, color=(0.3, 0.3, 0.32), rough=0.4, metal=0.8)
mdef('vidro_forno', None, color=(0.08, 0.08, 0.1), rough=0.05, spec=1.0); mdef('tapete', 'trama', 1.0, color=(0.71, 0.55, 1.0))
mdef('xilo_base', 'madeira', 1.0, rough=0.4); mdef('tambor', None, color=(0.86, 0.15, 0.15), rough=0.12, spec=0.8)
mdef('lapis', None, color=(1.0, 0.78, 0.1), rough=0.4); mdef('lapis_m', 'madeira', 1.0, color=(1.0, 0.85, 0.7)); mdef('grafite', None, color=(0.15, 0.15, 0.16), rough=0.3)
mdef('borracha_r', None, color=(1.0, 0.55, 0.65), rough=0.6)
for i, c in enumerate([(0.2, 0.35, 0.7), (0.75, 0.2, 0.2), (0.25, 0.55, 0.35), (0.9, 0.7, 0.2)]): mdef('livro%d' % i, 'trama', 2.0, color=c, rough=0.55)
mdef('papel_livro', None, color=(0.97, 0.95, 0.88), rough=0.8)
mdef('caneca', None, color=(0.95, 0.95, 0.97), rough=0.1, spec=0.7); mdef('cafe', None, color=(0.25, 0.14, 0.08), rough=0.05)
done = set(); MS = {m['u']: m for m in L['ms']}
def pos(m): e = m['mw']; return e[12], e[13], e[14]
def near(a, b, t=0.05): return abs(a-b) < t
# ---------- quarto lá fora ----------
floor('mesa', -70, 70, -70, 70, -0.02)
quad('parede', (-70, -0.02, -45), (140, 0, 0), (0, 60, 0)); box('rodape', 0, -0.02, -44.8, 140, 1.2, 0.4)
# janela: céu, moldura, peitoril e cortinas
quad('ceu', (-23, 16, -44.95), (22, 0, 0), (0, 16, 0), [(0, 0), (1, 0), (1, 1), (0, 1)])
for x0, x1, y0, y1 in [(-23.3, -0.7, 31.7, 32.3), (-23.3, -0.7, 15.7, 16.3), (-23.3, -22.7, 15.7, 32.3), (-1.3, -0.7, 15.7, 32.3), (-12.3, -11.7, 16, 32), (-23, -1, 23.7, 24.3)]:
    box('rodape', (x0+x1)/2, y0, -44.7, x1-x0, y1-y0, 0.5, bev=0.05)
box('rodape', -12, 15.2, -44.2, 24, 0.5, 1.6, bev=0.08)
for cx0, s in ((-25.5, 1), (1.5, -1)):
    for k in range(7): cyl('cortina', cx0+s*k*0.55, 12, -44.0+0.25*math.sin(k*1.7), 0.42, 22, 10)
cyl('cromo', -12, 34.3, -44.0, 0.15, 30, 10, rz=math.pi/2) if False else box('cromo', -12, 34.2, -44.0, 32, 0.25, 0.25, bev=0.1)
for m in L['ms']:
    if m['t'] == 'PlaneGeometry' and (near(m['mw'][14], -44.8, 0.2) or near(m['mw'][14], -45, 0.1) or near(m['mw'][13], -0.02)): done.add(m['u'])
# enfeites gigantes em cima da mesa (fora da gaiola)
def livro(x, y, z, w, h, d, k, ry=0):
    box('livro%d' % k, x, y, z, w, h, d, bev=0.15, ry=ry); box('papel_livro', x+0.12, y+0.25, z, w-0.2, h-0.5, d+0.02, ry=ry)
livro(30, 0, -20, 14, 2.4, 20, 0, 0.1); livro(30.5, 2.4, -20.5, 13, 2.0, 19, 1, -0.05); livro(29.5, 4.4, -19.5, 12, 2.6, 18, 2, 0.15)
frame(None)
# lápis deitado
cyl('lapis', -32, 0.9, 6, 0.9, 30, 6, rx=math.pi/2); cyl('lapis_m', -32, 0.9, 21, 0.9, 3.5, 24, r2=0.15, rx=math.pi/2)
cyl('grafite', -32, 0.9, 24.4, 0.16, 0.6, 12, r2=0.02, rx=math.pi/2); cyl('cromo', -32, 0.9, 4.6, 0.92, 1.4, 24, rx=math.pi/2)
cyl('borracha_r', -32, 0.9, 3.5, 0.9, 1.1, 24, rx=math.pi/2)
# caneca de café
cyl('caneca', 28, 0, 22, 4.5, 11, 40); cyl('cafe', 28, 10.2, 22, 4.2, 0.2, 40); tor('caneca', 32.6, 5.5, 22, 2.6, 0.6, 24, 10)
# ---------- chão de serragem com lascas soltas ----------
floor('serragem', -HALF, HALF, -HALF, HALF, 0.012)
for k in range(700):
    x, z = random.uniform(-HALF+0.3, HALF-0.3), random.uniform(-HALF+0.3, HALF-0.3)
    box('lasca', x, 0.012, z, random.uniform(0.08, 0.2), 0.01, random.uniform(0.04, 0.08), ry=random.uniform(0, 3.14), rx=random.uniform(-0.3, 0.3), rz=random.uniform(-0.3, 0.3))
for m in L['ms']:
    if m['t'] == 'PlaneGeometry' and near(m['mw'][13], 0.01) and m['pa']['width'] == 32: done.add(m['u'])
# ---------- bandeja de plástico, grades cromadas e trilhos ----------
for m in L['ms']:
    t, c, pa = m['t'], m['mat'] or m['c'], m['pa'] or {}
    if t == 'BoxGeometry' and c == 'blu' and near(m['mw'][13], 0.8):
        x, y, z = pos(m); box('pl_blu', x, 0, z, pa['width'], 1.55, pa['depth'], bev=0.08)
        box('pl_blu', x, 1.5, z, pa['width']+(0.12 if pa['width'] > 1 else 0.25), 0.12, pa['depth']+(0.12 if pa['depth'] > 1 else 0.25), bev=0.05)
        done.add(m['u'])
    elif m.get('inst') and c == 'metal':
        for e in m['inst']: cyl_m('cromo', e, 0.032, 0.032, pa['height'], 8)
        done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'pink' and (near(m['mw'][13], 1.6) or near(m['mw'][13], HT)):
        box_m('pl_pink', m['mw'], pa['width'], pa['height']+0.05, pa['depth']+0.05, bev=0.08); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'wht' and pa.get('height') == 0.08 and pa['width'] > 10:   # borda branca dos andares
        box_m('pl_wht', m['mw'], pa['width'], pa['height'], pa['depth'], bev=0.03); done.add(m['u'])
# presilhas da grade na bandeja
for k in range(-14, 15, 4):
    for x, z, ry in ((k, -16.32, 0), (k, 16.32, 0), (-16.32, k, 1.57), (16.32, k, 1.57)): box('pl_wht', x, 1.3, z, 0.6, 0.5, 0.18, bev=0.05, ry=ry)
# ---------- caixas do jogo: andares, postes, escadas, casinha, restaurante ----------
for b in L['bx']:
    if not b['vis']: continue
    x, y, z, w, h, d = b['p']; m = b['m']; mt = 'pl_'+m if m in PL else None
    if m in ('pink', 'yel', 'grn') and near(h, 0.3) and w > 5:   # piso do andar com furinhos de encaixe
        box(mt, x, y, z, w, h, d, bev=0.06)
    elif m == 'wht' and near(w, 0.35) and near(d, 0.35):   # poste redondo com anéis
        cyl('pl_wht', x, y, z, 0.2, h, 16); cyl('pl_wht', x, y, z, 0.28, 0.12, 16); cyl('pl_wht', x, y+h-0.12, z, 0.28, 0.12, 16)
    elif (near(w, 0.75) or near(d, 0.75)) and m in ('wht', 'org', 'blu', 'pur'):   # degrau de plástico
        box(mt, x, y, z, w, h, d, bev=0.05)
        box('pl_wht' if m != 'wht' else 'pl_'+{'wht': 'wht'}[m], x, y+h-0.02, z, w*0.9 if near(w, 0.75) else w-0.2, 0.03, d-0.2 if near(w, 0.75) else d*0.9, bev=0.01)
    elif m == 'yel':   # casinha de madeira
        box('casinha', x, y, z, w, h, d, bev=0.02)
        if w < 0.3: [box('casinha_esc', x, y+0.3+k*0.45, z, w+0.02, 0.05, d+0.02) for k in range(4)]
        else: [box('casinha_esc', x, y+0.3+k*0.45, z, w+0.02, 0.05, d+0.02) for k in range(4) if y+0.3+k*0.45 < y+h]
    elif m == 'red' and near(w, 2.8):   # telhado de telhas com beiral
        box('telha', x, y, z, w+0.2, h, d+0.2, bev=0.04); box('casinha_esc', x, y-0.05, z, w+0.25, 0.08, d+0.25)
        cyl('casinha_esc', x, y+h, z+d/2-0.2, 0.08, 0.3, 8) if False else None
    elif m == 'wht' and near(w, 9.4):   # balcão do restaurante
        box('pl_wht', x, y, z, w, h, d, bev=0.04)
        for k in range(6): box('pl_red', x-w/2+0.8+k*1.57, y+0.15, z+d/2, 1.2, 0.45, 0.03, bev=0.02)
    elif m == 'pink' and near(w, 0.55):   # banquinho redondo
        cyl('cromo', x, y, z, 0.05, h-0.1, 8); cyl('cromo', x, y, z, 0.24, 0.03, 16); cyl('pl_red', x, y+h-0.12, z, 0.3, 0.12, 20)
        tor('pl_red', x, y+h, z, 0.25, 0.05, 20, 8, rx=math.pi/2)
    elif m == 'pink':   # suporte da roda
        box(mt, x, y, z, w, h, d, bev=0.06)
    elif m == 'org':
        box(mt, x, y, z, w, h, d, bev=0.05)
    else: continue
    if b['mesh']: done.add(b['mesh'])
# ---------- outras peças (pelo tipo e cor) ----------
for m in L['ms']:
    if not m['st'] or m['u'] in done or m['tr'] or m['sh'] or m['root']: continue
    t, c, e = m['t'], m['mat'] or m['c'], m['mw']; x, y, z = pos(m); pa = m['pa'] or {}
    if t == 'CylinderGeometry' and c == 'grn':   # tampa do bebedouro + suporte de arame
        cyl_m('pl_grn', e, pa['radiusTop'], pa['radiusBottom'], pa['height'], 24)
        for yy in (0.9, 1.8): tor('cromo', x, yy, z, 0.38, 0.03, 20, 6, rx=math.pi/2)
        box('cromo', x, 0.9, z+0.37, 0.05, 1.0, 0.05); done.add(m['u'])
    elif t == 'CylinderGeometry' and c == 'metal' and near(y, 0.3):
        cyl_m('cromo', e, 0.045, 0.05, pa['height'], 12); sph('cromo', x, y-0.02, z-0.44, 0.06, seg=10); done.add(m['u'])
    elif t == 'CylinderGeometry' and c == 'org' and near(y, 0.2):   # comedouro de cerâmica
        cyl('ceramica', x, 0, z, 0.72, 0.42, 32, r2=0.92); tor('ceramica', x, 0.42, z, 0.88, 0.06, 32, 8, rx=math.pi/2)
        cyl('ceramica_in', x, 0.34, z, 0.8, 0.02, 32); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'red' and near(pa['width'], 9.6):   # tampo do balcão
        box_m('pl_red', e, pa['width'], pa['height'], pa['depth'], bev=0.03); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'dark':   # chapa / fogão
        frame(e); box('preto', 0, -0.45, 0, 2.2, 0.9, 0.8, bev=0.04); box('grelha', 0, 0.45, 0, 2.0, 0.03, 0.7)
        for k in range(9): box('grelha', -0.9+k*0.225, 0.47, 0, 0.03, 0.03, 0.66)
        for k in range(3): cyl('cromo', -0.6+k*0.6, 0.1, 0.42, 0.07, 0.06, 12, rx=math.pi/2)
        frame(); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'metal':   # forno
        frame(e); box('cromo', 0, -0.8, 0, 1.6, 1.6, 0.8, bev=0.05); box('vidro_forno', 0, -0.6, 0.4, 1.2, 0.9, 0.03, bev=0.02)
        box('cromo', 0, 0.5 - 0.0, 0.46, 1.1, 0.06, 0.06, bev=0.02); [cyl('preto', -0.5+k*0.33, 0.55, 0.41, 0.06, 0.05, 12, rx=math.pi/2) for k in range(4)]
        frame(); done.add(m['u'])
    elif t == 'CylinderGeometry' and c == 'yel' and near(pa['radiusTop'], 0.75):   # mesa redonda
        cyl('pl_yel', x, y-0.04, z, 0.75, 0.08, 40); tor('pl_yel', x, y, z, 0.74, 0.04, 40, 8, rx=math.pi/2); done.add(m['u'])
    elif t == 'CylinderGeometry' and c == 'wht' and near(pa['radiusTop'], 0.1):   # pé da mesa
        cyl('cromo', x, y-0.31, z, 0.07, 0.62, 12); cyl('cromo', x, y-0.31, z, 0.45, 0.04, 24, r2=0.3); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'pur':   # tapete do jogo da velha
        box_m('tapete', e, pa['width'], pa['height']+0.02, pa['depth'], bev=0.02); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'wht' and near(y, 7.25):   # linhas do jogo da velha
        box_m('pl_wht', e, pa['width'], pa['height']+0.01, pa['depth'], bev=0.005); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'wood':   # base do xilofone
        frame(e); box('xilo_base', 0, -0.015, 0, 6.6, 0.05, 1.5, bev=0.02)
        for s in (-1, 1): box('xilo_base', 0, 0.02, s*0.55, 6.6, 0.05, 0.12, bev=0.02)
        frame(); done.add(m['u'])
    elif t == 'CylinderGeometry' and c == 'red' and near(pa['radiusTop'], 0.6):   # tambor com aros e parafusos
        cyl('tambor', x, y-0.04, z, 0.58, 0.08, 32); tor('cromo', x, y+0.04, z, 0.58, 0.025, 32, 6, rx=math.pi/2); tor('cromo', x, y-0.04, z, 0.58, 0.025, 32, 6, rx=math.pi/2)
        for k in range(8): a = k*math.pi/4; cyl('cromo', x+math.cos(a)*0.6, y-0.04, z+math.sin(a)*0.6, 0.02, 0.09, 6)
        done.add(m['u'])
    elif t == 'TorusGeometry' and c == 'blu':   # cama elástica: aro, molas e pernas
        R = pa['radius']; cyl('cromo', x, y-0.33, z, 0.0, 0.0, 4) if False else None
        tor('cromo', x, y, z, R+0.05, 0.05, 40, 8, rx=math.pi/2); tor('pl_blu', x, y+0.02, z, R-0.05, 0.1, 40, 10, rx=math.pi/2)
        for k in range(6): a = k*math.pi/3; cyl('cromo', x+math.cos(a)*(R+0.05), y-0.35, z+math.sin(a)*(R+0.05), 0.04, 0.35, 8)
        done.add(m['u'])
    elif t == 'TorusGeometry' and c in ('org', 'pur'):
        tor_m('pl_'+c, e, pa['radius'], pa['tube'], seg=36, seg2=10); done.add(m['u'])
    elif t == 'BoxGeometry' and c == 'ff8fb8':   # moldura do espelho
        box_m('pl_pink', e, pa['width'], pa['height'], pa['depth']+0.04, bev=0.05); done.add(m['u'])
# ---------- monta, assa a luz e salva ----------
objs = kit.build()
lm = kit.bake_lm(objs, res=RES, spp=SPP, sky=(1.1, 1.05, 0.95), gnd=(0.6, 0.5, 0.38),
                 sun=((1.0, 0.95, 0.85), math.pi*0.9, (-6, -20, -10)), target=1.0, name='h_lm')
kit.export(RM+'h_re.glb')
hide = [MS[u]['k'] for u in done if u in MS and MS[u]['k']]
left = [(m['t'], m['mat'] or m['c']) for m in L['ms'] if m['st'] and m['u'] not in done and not m['tr'] and not m['sh']]
print('sobrou (fica do jogo):', collections.Counter(left).most_common(30))
out = {'glb': base64.b64encode(open(RM+'h_re.glb', 'rb').read()).decode(), 'lm': 'data:image/jpeg;base64,'+base64.b64encode(lm).decode(), 'hide': hide}
open('/home/user/jogo-de-gilla-para-celular/gatolandia/refeito/h.js', 'w').write('window.RW_h='+json.dumps(out, separators=(',', ':'))+';')
print('pronto: esconde', len(hide), 'glb KB', os.path.getsize(RM+'h_re.glb')//1024, 'luz KB', len(lm)//1024)
