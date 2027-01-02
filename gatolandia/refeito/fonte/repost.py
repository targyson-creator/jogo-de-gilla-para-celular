# repost.py nome alvo: refaz o JPEG da luz a partir do EXR, com curva que segura os claros
import bpy,sys,numpy as np,io,base64,json
from PIL import Image
a=sys.argv[sys.argv.index('--')+1:];nm=a[0];tgt=float(a[1]);W=a[2]
im=bpy.data.images.load('/tmp/claude-0/s/930830437848/scratchpad/kit/%s_dn.exr'%nm);res=im.size[0]
px=np.array(im.pixels[:],np.float32).reshape(res,res,4);rgb=px[...,:3];al=px[...,3]
print('alpha uniq',np.unique(al.round(2))[:5])
cov=(rgb.sum(-1)>1e-5)
lum=(0.3*rgb[...,0]+0.6*rgb[...,1]+0.1*rgb[...,2])[cov];K=tgt/np.percentile(lum,70)
LF=float(a[3]) if len(a)>3 else 0;x=rgb*K;x=LF+(1-LF)*x;x=x*1.5/(1+0.5*x)   # 1 fica 1, os claros encolhem
s=np.clip(x,0,4)**(1/2.2)/2
out=Image.fromarray((np.clip(s,0,1)*255+0.5).astype(np.uint8)[::-1]);buf=io.BytesIO();out.save(buf,'JPEG',quality=85);out.save('/tmp/claude-0/s/930830437848/scratchpad/kit/%s.jpg'%nm,quality=85)
P='/home/user/jogo-de-gilla-para-celular/gatolandia/refeito/%s.js'%W;t=open(P).read();pre='window.RW_%s='%W
d=json.loads(t[len(pre):-1]);d['lm']='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
open(P,'w').write(pre+json.dumps(d,separators=(',',':'))+';');print('ok K',K)
