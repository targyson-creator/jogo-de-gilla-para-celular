# Texturas da Backrooms nova, feitas do zero com ruído (todas repetem sem emenda)
import numpy as np
from PIL import Image, ImageFilter
rng = np.random.default_rng(7)
def noise(n, oct=5, base=4):
    out = np.zeros((n, n))
    for o in range(oct):
        f = base * 2**o; g = rng.random((f, f))
        im = Image.fromarray((g*255).astype(np.uint8)).resize((n, n), Image.BICUBIC) if False else None
        # ruído periódico: tile da grade e interpola
        gg = np.tile(g, (3, 3)); im = Image.fromarray((gg*255).astype(np.uint8)).resize((n*3, n*3), Image.BICUBIC)
        a = np.asarray(im, float)[n:2*n, n:2*n]/255
        out += a / 2**o
    out -= out.min(); return out/out.max()
def save(a, name, q=None):
    Image.fromarray(np.clip(a*255, 0, 255).astype(np.uint8)).save(name+'.png')
N = 1024
# papel de parede: amarelo-mostarda com listras finas e losangos bem apagados, manchas de umidade
y, x = np.mgrid[0:N, 0:N]/N
stripe = 0.5+0.5*np.cos(x*2*np.pi*16)
diam = (np.abs(((x*8) % 1)-0.5)+np.abs(((y*8) % 1)-0.5))
motif = np.clip(1-np.abs(diam-0.32)*18, 0, 1)
n1 = noise(N, 6, 4); n2 = noise(N, 4, 2)
stain = np.clip((n2-0.62)*4, 0, 1)
base = np.array([0.80, 0.70, 0.36])
c = base[None, None, :]*(0.93+0.05*stripe[..., None]+0.04*motif[..., None]+0.08*(n1[..., None]-0.5))
c = c*(1-0.28*stain[..., None]) + np.array([0.45, 0.36, 0.14])*0.28*stain[..., None]
# escorrido de baixo (parte de baixo da textura = perto do chão)
drip = np.clip((y-0.75)*4, 0, 1)*(0.5+0.5*noise(N, 3, 16))
c = c*(1-0.22*drip[..., None])
save(c, 'papel')
# carpete: fibras (ruído fino) + manchas escuras de umidade
f1 = noise(N, 3, 128); f2 = noise(N, 5, 8); wet = np.clip((noise(N, 4, 3)-0.55)*3, 0, 1)
cc = np.array([0.62, 0.53, 0.30])[None, None, :]*(0.8+0.3*f1[..., None]+0.15*(f2[..., None]-0.5))
cc = cc*(1-0.35*wet[..., None])
save(cc, 'carpete')
# forro do teto: placas 2x2 por textura, com bordas e pontinhos
t = np.ones((N, N))*0.86
g = ((x*2) % 1 < 0.012) | ((y*2) % 1 < 0.012) | ((x*2) % 1 > 0.988) | ((y*2) % 1 > 0.988)
sp = (rng.random((N, N)) < 0.04).astype(float)
sp = np.asarray(Image.fromarray((sp*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), float)/255
t = t - 0.25*sp - 0.05*noise(N, 4, 4)
t[g] = 0.55
ceil = np.stack([t*0.98, t*0.95, t*0.86], -1)
ceil = ceil*(1-0.07*np.clip((noise(N, 3, 2)-0.6)*3, 0, 1))[..., None]
save(ceil, 'forro')
# luz: painel difusor branco com grade de plástico
M = 256; yy, xx = np.mgrid[0:M, 0:M]/M
L = 0.92+0.08*np.cos(xx*2*np.pi*12)*np.cos(yy*2*np.pi*6)
edge = (xx < 0.04) | (xx > 0.96) | (yy < 0.08) | (yy > 0.92)
L[edge] = 0.35
save(np.stack([L, L*0.99, L*0.9], -1), 'luz')
# carpete do escritório: cinza-azulado com padrão de quadradinhos
sq = ((np.floor(x*32)+np.floor(y*32)) % 2)
oc = np.array([0.30, 0.34, 0.40])[None, None, :]*(0.85+0.08*sq[..., None]+0.3*(f1[..., None]-0.5)+0.1*(f2[..., None]-0.5))
save(oc, 'carpete_esc')
# ouro: metal escovado com brilho
br = noise(N, 2, 64); sw = 0.5+0.5*np.sin(y*2*np.pi*3+n2*4)
gold = np.array([0.86, 0.66, 0.24])[None, None, :]*(0.75+0.25*sw[..., None]+0.1*(br[..., None]-0.5))
save(gold, 'ouro')
# azulejo branco (sala afundada) com rejunte e sujeira
tl = ((x*8) % 1 < 0.03) | ((y*8) % 1 < 0.03)
az = np.ones((N, N))*0.88 - 0.06*noise(N, 4, 8)
az[tl] = 0.5
dirt = np.clip((noise(N, 4, 3)-0.55)*2.5, 0, 1)
azc = np.stack([az*0.9, az*0.95, az*0.97], -1)*(1-0.12*dirt[..., None])
save(azc, 'azulejo')
# madeira de mesa
w = noise(N, 2, 4); grain = 0.5+0.5*np.sin(x*2*np.pi*40+w*10)
wd = np.array([0.55, 0.38, 0.22])[None, None, :]*(0.8+0.2*grain[..., None])
save(wd, 'madeira')
# metal cinza (armários, arquivos) e concreto
mt = np.array([0.55, 0.57, 0.58])[None, None, :]*(0.9+0.1*(br[..., None]-0.5)+0.05*(n1[..., None]-0.5))
save(mt, 'metal')
con = 0.55+0.25*(noise(N, 6, 4)-0.5)
save(np.stack([con, con*0.98, con*0.93], -1), 'concreto')
# tecido (cadeiras)
fab = 0.2+0.05*noise(N, 3, 96)
save(np.stack([fab, fab*1.05, fab*1.25], -1), 'tecido')
# rodapé marrom
save(np.stack([np.full((64, 64), 0.32), np.full((64, 64), 0.24), np.full((64, 64), 0.13)], -1), 'rodape')
print('ok')
