# Texturas novas do kit (todas repetem sem emenda), 512px
import numpy as np
from PIL import Image
rng=np.random.default_rng(11)
def noise(n,oct=5,base=4):
    out=np.zeros((n,n))
    for o in range(oct):
        f=base*2**o;g=rng.random((f,f));gg=np.tile(g,(3,3))
        a=np.asarray(Image.fromarray((gg*255).astype(np.uint8)).resize((n*3,n*3),Image.BICUBIC),float)[n:2*n,n:2*n]/255
        out+=a/2**o
    out-=out.min();return out/out.max()
def save(a,name):Image.fromarray(np.clip(a*255,0,255).astype(np.uint8)).save(name+'.png')
N=512;y,x=np.mgrid[0:N,0:N]/N
def grid(n,w):  # linhas de rejunte
    gx=np.minimum((x*n)%1,1-(x*n)%1);gy=np.minimum((y*n)%1,1-(y*n)%1);return np.clip(1-np.minimum(gx,gy)/w,0,1)
n1=noise(N,6,4);n2=noise(N,4,2)
# pastilha azul da piscina (8x8 por metro de textura), cada pastilha um tom
cell=(np.floor(x*8)+np.floor(y*8)*8).astype(int);tone=rng.random(64)[cell%64]
c=np.stack([0.18+0.08*tone,0.55+0.1*tone,0.78+0.08*tone],-1)*(0.95+0.08*(n1[...,None]-0.5))
g=grid(8,0.06)[...,None];save(c*(1-g)+np.array([0.85,0.9,0.9])*g,'pastilha')
# azulejo branco limpo (4x4)
c=np.array([0.93,0.95,0.95])*(0.97+0.05*(n1[...,None]-0.5));g=grid(4,0.025)[...,None];save(c*(1-g)+np.array([0.7,0.74,0.75])*g,'azulejo_b')
# asfalto/concreto de garagem com manchas de óleo
a=0.36+0.12*(noise(N,7,16)-0.5)+0.05*(n1-0.5);oil=np.clip((noise(N,3,3)-0.66)*3,0,1)
sp=rng.random((N,N))>0.985;a=a+sp*0.12;c=np.stack([a,a,a*1.02],-1)*(1-0.45*oil[...,None]);save(c,'asfalto')
# papel de parede de festa: listras rosa e bolinhas coloridas
st=0.5+0.5*np.sign(np.sin(x*2*np.pi*8));c=np.where(st[...,None]>0.5,[0.98,0.86,0.92],[0.99,0.95,0.97])
for k in range(60):
    cx,cy=rng.random(2);col=[[1,.35,.55],[.3,.56,.86],[1,.82,.25],[.37,.88,.48],[.7,.55,1]][k%5]
    d=np.sqrt(np.minimum(abs(x-cx),1-abs(x-cx))**2+np.minimum(abs(y-cy),1-abs(y-cy))**2);c=np.where((d<0.012)[...,None],col,c)
c=c*(0.96+0.06*(n1[...,None]-0.5));save(c,'papel_festa')
# piso vinílico xadrez rosa/azul (4x4)
ch=((np.floor(x*4)+np.floor(y*4))%2)[...,None];c=ch*np.array([1,.84,.92])+(1-ch)*np.array([.84,.93,1]);c=c*(0.95+0.06*(n1[...,None]-0.5));g=grid(4,0.01)[...,None];save(c*(1-0.3*g),'vinil')
# papel escuro e mofado (sala escura)
c=np.array([0.42,0.37,0.22])*(0.9+0.1*np.cos(x*2*np.pi*16)[...,None]+0.15*(n1[...,None]-0.5));m=np.clip((n2-0.55)*3,0,1)[...,None];save(c*(1-0.5*m),'papel_escuro')
# tecido (trama) cinza claro: a cor vem do material
w=0.5+0.25*np.sin(x*2*np.pi*128)*np.sin(y*2*np.pi*128)+0.25*np.sin((x+y)*2*np.pi*64);a=0.8+0.12*(w-0.5)+0.1*(n1-0.5);save(np.stack([a,a,a],-1),'trama')
# madeira de caixote (tábuas claras com nós)
pl=(np.floor(y*4));g=noise(N,5,8);grain=0.5+0.5*np.sin((x*40+g*6+pl*3)*2*np.pi/4)
a=0.62+0.08*grain-0.1*(((y*4)%1)<0.03)+0.08*(n1-0.5);c=np.stack([a*1.0,a*0.78,a*0.5],-1);save(c,'caixote')
# folha verde (nervura no meio da textura, u ao longo da folha)
v=np.abs(y-0.5)*2;a=0.35+0.1*(n1-0.5)-0.12*np.exp(-v*v*400)+0.06*np.sin(x*60+v*20)
c=np.stack([a*0.55,a*1.15,a*0.45],-1);save(c,'folha')
# cerâmica terracota
a=0.55+0.08*(n1-0.5)+0.04*np.sin(y*2*np.pi*24);save(np.stack([a*1.25,a*0.7,a*0.45],-1),'terracota')
# inox escovado
a=0.66+0.06*(noise(N,6,4)-0.5)+0.04*np.sin(x*2*np.pi*300+noise(N,3,8)*20);save(np.stack([a,a,a*1.02],-1),'inox')
# tinta de carro (cor vem do material): leve
save(np.full((8,8,3),0.95),'liso')
print('ok')
