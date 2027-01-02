import numpy as np
from PIL import Image
rng=np.random.default_rng(23)
exec(open('tex2.py').read().split("N=512")[0].split("rng=np.random.default_rng(11)")[1])
N=512;y,x=np.mgrid[0:N,0:N]/N
# serragem: lascas de madeira clara em várias direções
im=np.zeros((N,N,3))+np.array([0.62,0.47,0.3])
from PIL import ImageDraw
I=Image.fromarray((im*255).astype(np.uint8));d=ImageDraw.Draw(I)
for k in range(2600):
    cx,cy=rng.random(2)*N;a=rng.random()*np.pi;L=8+rng.random()*22;w=3+rng.random()*5;l=0.55+rng.random()*0.35
    col=tuple(int(v*255) for v in np.array([0.95,0.78,0.52])*l)
    pts=[(cx+np.cos(a)*L+np.sin(a)*w,cy+np.sin(a)*L-np.cos(a)*w),(cx+np.cos(a)*L-np.sin(a)*w,cy+np.sin(a)*L+np.cos(a)*w),(cx-np.cos(a)*L-np.sin(a)*w,cy-np.sin(a)*L+np.cos(a)*w),(cx-np.cos(a)*L+np.sin(a)*w,cy-np.sin(a)*L-np.cos(a)*w)]
    for ox in (-N,0,N):
        for oy in (-N,0,N):d.polygon([(p[0]+ox,p[1]+oy) for p in pts],fill=col)
I.save('serragem.png')
# plástico: quase liso, com leve granulado (cor vem do material)
a=0.93+0.05*(noise(N,6,16)-0.5);Image.fromarray((np.stack([a,a,a],-1)*255).astype(np.uint8)).save('plastico.png')
# telha (escamas)
row=np.floor(y*8);xx=(x*6+0.5*(row%2))%1;yy=(y*8)%1;sc=np.clip(1-((xx-0.5)**2*4+(yy)**2*1.2),0,1)
a=0.55+0.35*sc+0.06*(noise(N,5,8)-0.5);Image.fromarray((np.clip(np.stack([a,a*0.92,a*0.88],-1),0,1)*255).astype(np.uint8)).save('telha.png')
# tinta de parede com leve textura
a=0.9+0.05*(noise(N,6,8)-0.5);Image.fromarray((np.stack([a,a,a],-1)*255).astype(np.uint8)).save('tinta_parede.png')
# céu da janela
a=np.stack([0.55+0.25*y,0.78+0.15*y,1.0-0.02*y],-1);n=noise(N,5,4);cl=np.clip((n-0.6)*3,0,1)[...,None];a=a*(1-cl)+cl
Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save('ceu.png')
# capa de livro (listras) e grafite do lápis
print('ok')
