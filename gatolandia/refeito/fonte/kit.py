# kit.py: peças básicas pro Blender em coordenadas do jogo (x, y pra cima, z). Junta tudo por material e exporta GLB.
import bpy,bmesh,math,os
from mathutils import Matrix,Vector,Euler
DIR=os.path.dirname(os.path.abspath(__file__))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
OBJS={}  # material -> lista de bmesh prontos (em coords do Blender)
def _b2(x,y,z):return Vector((x,-z,y))
G2B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
FR=[Matrix.Identity(4)]
def frame(e=None):
    """e = matrixWorld do three (16 números, coluna por coluna); None volta pro normal"""
    FR[0]=Matrix.Identity(4) if e is None else Matrix([[e[j*4+i] for j in range(4)] for i in range(4)])
def _put(mat,bm,loc,rot=(0,0,0),scl=(1,1,1)):
    # bm já em coords do jogo; rot em radianos (ry gira em volta do eixo vertical)
    M=G2B@FR[0]@Matrix.Translation(Vector(loc))@Euler(rot,'YXZ').to_matrix().to_4x4()@Matrix.Diagonal(Vector((*scl,1)))
    bmesh.ops.transform(bm,matrix=M,verts=bm.verts[:]);OBJS.setdefault(mat,[]).append(bm)
def box(mat,x,y0,z,w,h,d,bev=0,ry=0,rx=0,rz=0,seg=2):
    """caixa com base em (x,y0,z) e tamanho w,h,d (w em x, d em z)"""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.scale(bm,vec=(w,d,h),verts=bm.verts)  # blender: x=w, y=d(-z), z=h
    if bev>0:bmesh.ops.bevel(bm,geom=bm.verts[:]+bm.edges[:],offset=min(bev,w/2.01,h/2.01,d/2.01),segments=seg,affect='EDGES',profile=0.5)
    bmesh.ops.translate(bm,vec=(0,0,h/2),verts=bm.verts)
    bm.transform(G2B.inverted());_put(mat,bm,(x,y0,z),(rx,ry,rz));return bm
def box2(mat,x0,x1,y0,y1,z0,z1,bev=0):return box(mat,(x0+x1)/2,y0,(z0+z1)/2,x1-x0,y1-y0,z1-z0,bev)
def cyl(mat,x,y0,z,r,h,seg=16,r2=None,rx=0,ry=0,rz=0,caps=True):
    """cilindro em pé com base em (x,y0,z) (gire com rx/rz pra deitar)"""
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=caps,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    bmesh.ops.translate(bm,vec=(0,0,h/2),verts=bm.verts);bm.transform(G2B.inverted());_put(mat,bm,(x,y0,z),(rx,ry,rz));return bm
def sph(mat,x,y,z,r,sx=1,sy=1,sz=1,seg=16,ry=0):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=max(6,seg//2),radius=r)
    bm.transform(G2B.inverted());_put(mat,bm,(x,y,z),(0,ry,0),(sx,sy,sz));return bm
def tor(mat,x,y,z,R,r,seg=24,seg2=8,rx=0,ry=0,rz=0,arc=2*math.pi):
    bm=bmesh.new();vs=[]
    n=seg if arc>=2*math.pi-1e-4 else seg+1
    for i in range(n):
        a=arc*i/seg;row=[]
        for j in range(seg2):
            b=2*math.pi*j/seg2;rr=R+r*math.cos(b);row.append(bm.verts.new((rr*math.cos(a),rr*math.sin(a),r*math.sin(b))))
        vs.append(row)
    for i in range(seg if n==seg else seg):
        i2=(i+1)%n
        for j in range(seg2):
            j2=(j+1)%seg2;bm.faces.new((vs[i][j],vs[i2][j],vs[i2][j2],vs[i][j2]))
    # toro deitado no plano x-y do blender = de pé no jogo; rx=pi/2 deita no chão
    _put(mat,bm,(x,y,z),(rx,ry,rz));return bm
def quad(mat,p,u,v,uv=None):
    """retângulo plano: canto p, lados u e v (coords do jogo); a face olha pra u x v. uv=[(u,v)x4] pra textura fixa"""
    bm=bmesh.new();P=[Vector(p),Vector(p)+Vector(u),Vector(p)+Vector(u)+Vector(v),Vector(p)+Vector(v)]
    f=bm.faces.new([bm.verts.new(q) for q in P])
    if uv:
        L=bm.loops.layers.uv.new('UVMap')
        for lp,t in zip(f.loops,uv):lp[L].uv=t
    _put(mat,bm,(0,0,0));return bm
def floor(mat,x0,x1,z0,z1,y=0):return quad(mat,(x0,y,z1),(x1-x0,0,0),(0,0,z0-z1))
def ceil(mat,x0,x1,z0,z1,y):return quad(mat,(x0,y,z0),(x1-x0,0,0),(0,0,z1-z0))
def mesh_raw(mat,verts,faces):
    bm=bmesh.new();vv=[bm.verts.new((x,y,z)) for x,y,z in verts]
    for f in faces:
        try:bm.faces.new([vv[i] for i in f])
        except ValueError:pass
    _put(mat,bm,(0,0,0));return bm
# ---------- materiais ----------
MATDEF={}
ARCH=set()  # materiais do 'prédio' (chão, parede, teto) que recebem a luz assada
def mdef(name,tex=None,tile=1.0,color=(1,1,1),rough=0.8,metal=0.0,emit=0.0,ecolor=None,spec=0.4,keepuv=False,alpha=1.0,bake=None):
    MATDEF[name]=dict(tex=tex,tile=tile,color=color,rough=rough,metal=metal,emit=emit,ecolor=ecolor,spec=spec,keepuv=keepuv,alpha=alpha,bake=(name in ARCH) if bake is None else bake)
IMG={}
def _lin(c):return tuple((v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4) for v in c)
def material(n):
    d=MATDEF[n];m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=d['rough'];b.inputs['Metallic'].default_value=d['metal'];b.inputs['Specular IOR Level'].default_value=d['spec']
    b.inputs['Base Color'].default_value=(*_lin(d['color']),1)
    if d['tex']:
        fn=d['tex']
        if d['color']!=(1,1,1):
            from PIL import Image
            import numpy as np
            fn=d['tex']+'_'+n;a=np.asarray(Image.open(os.path.join(DIR,d['tex']+'.png')).convert('RGB'),float)*np.array(d['color'])
            Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(os.path.join(DIR,fn+'.png'))
        if fn not in IMG:IMG[fn]=bpy.data.images.load(os.path.join(DIR,fn+'.png'))
        t=nt.nodes.new('ShaderNodeTexImage');t.image=IMG[fn];b.inputs['Base Color'].default_value=(1,1,1,1)
        nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
        if d['alpha']<1:t.image.alpha_mode='NONE'
    if d['alpha']<1:
        b.inputs['Alpha'].default_value=d['alpha'];m.blend_method='BLEND'
    if d['emit']>0:
        b.inputs['Emission Color'].default_value=(*_lin(d['ecolor'] or d['color']),1);b.inputs['Emission Strength'].default_value=d['emit']
        if d['tex'] and d['keepuv']:nt.links.new(t.outputs['Color'],b.inputs['Emission Color'])
    return m
def build(export_path=None,extra_objs=()):
    sc=bpy.context.scene;made=[]
    for mat,bms in OBJS.items():
        big=bmesh.new()
        for bm in bms:
            me=bpy.data.meshes.new('t');bm.to_mesh(me);big.from_mesh(me);bpy.data.meshes.remove(me);bm.free()
        me=bpy.data.meshes.new(mat);big.to_mesh(me);big.free()
        ob=bpy.data.objects.new(mat,me);sc.collection.objects.link(ob);me.materials.append(material(mat))
        for p in me.polygons:p.use_smooth=False
        made.append(ob)
    # UV em caixa (cube projection) do tamanho do "tile" de cada material
    for ob in made:
        for o in sc.objects:o.select_set(False)
        bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles(threshold=0.0005)
        if not MATDEF[ob.name]['keepuv']:bpy.ops.uv.cube_project(cube_size=MATDEF[ob.name]['tile'],correct_aspect=False,scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        # suaviza as quinas arredondadas (ângulo)
        try:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        except Exception:pass
    OBJS.clear()
    if export_path is None:return made
    tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in made)
    bpy.ops.wm.save_as_mainfile(filepath=export_path.replace('.glb','.blend'))
    bpy.ops.export_scene.gltf(filepath=export_path,export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_apply=True)
    print('GLB',export_path,'tris',tris,'mats',len(made));return made

def box_m(mat,e,w,h,d,bev=0,dy=0):
    """caixa do three (BoxGeometry w,h,d centrada) usando a matrixWorld e"""
    frame(e);box(mat,0,-h/2+dy,0,w,h,d,bev);frame()
def cyl_m(mat,e,rt,rb,h,seg=16,caps=True):
    frame(e);cyl(mat,0,-h/2,0,rb,h,seg,r2=rt,caps=caps);frame()
def tor_m(mat,e,R,r,arc=2*math.pi,seg=24,seg2=8):
    frame(e);tor(mat,0,0,0,R,r,seg,seg2,arc=arc);frame()
def plane_m(mat,e,w,h,uv=None):
    frame(e);quad(mat,(-w/2,-h/2,0),(w,0,0),(0,h,0),uv);frame()
def leaf(mat,x,y,z,ang,length,width,droop=0.35,tilt=0.9,seg=6):
    """folha curvada saindo de (x,y,z) na direção ang"""
    vs=[];fs=[]
    for i in range(seg+1):
        t=i/seg;r=length*t;hgt=math.sin(t*math.pi*0.5)*length*math.cos(tilt)*0.9-droop*length*t*t
        wd=width*math.sin(math.pi*min(1,t*1.05))*0.5+0.004
        cx,cz=math.cos(ang)*r*math.sin(tilt),math.sin(ang)*r*math.sin(tilt)
        px,pz=-math.sin(ang)*wd,math.cos(ang)*wd
        vs+=[(x+cx+px,y+hgt+wd*0.25,z+cz+pz),(x+cx-px,y+hgt+wd*0.25,z+cz-pz)]
        if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
    return mesh_raw(mat,vs,fs)

def bake_lm(objs,res=2048,spp=48,sky=(0.2,0.2,0.2),gnd=(0.05,0.05,0.05),sun=None,target=1.0,name='lm'):
    """assa a luz (direta + rebatida) de todos os objs numa imagem só, 2º UV 'lm'. Devolve bytes JPEG e o fator do jogo"""
    import numpy as np,io
    from PIL import Image
    sc=bpy.context.scene;rec=[o for o in objs if MATDEF[o.name]['bake']]
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;bg=nt.nodes['Background']
    tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*gnd,1);mx.inputs[7].default_value=(*sky,1)
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],mx.inputs[0]);nt.links.new(mx.outputs[2],bg.inputs[0])
    if sun:
        col,energy,dirg=sun;d=bpy.data.lights.new('sol','SUN');d.color=col;d.energy=energy;d.angle=math.radians(2)
        ob=bpy.data.objects.new('sol',d);sc.collection.objects.link(ob);v=Vector((dirg[0],-dirg[2],dirg[1]));ob.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    for o in sc.objects:o.select_set(False)
    for o in rec:
        o.data.uv_layers.new(name='lm');o.data.uv_layers.active=o.data.uv_layers['lm'];o.select_set(True)
    bpy.context.view_layer.objects.active=rec[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=3.0/res,area_weight=0.0,scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=3.0/res,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
    img=bpy.data.images.new(name,res,res,float_buffer=True,alpha=True);img.generated_color=(0,0,0,0);tmp=[]
    for o in rec:
        for m in o.data.materials:
            n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;m.node_tree.nodes.active=n;tmp.append((m,n))
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=spp;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=1
    sc.render.bake.margin=8;sc.render.bake.use_pass_direct=True;sc.render.bake.use_pass_indirect=True;sc.render.bake.use_pass_color=False
    import time;t0=time.time();bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=8,use_clear=True);print('bake',round(time.time()-t0),'s')
    cov=np.array(img.pixels[:],np.float32).reshape(res,res,4)[...,3]>0.5
    sc.use_nodes=True;ct=sc.node_tree;[ct.nodes.remove(x) for x in list(ct.nodes)]
    na=ct.nodes.new('CompositorNodeImage');na.image=img;nd=ct.nodes.new('CompositorNodeDenoise');nd.use_hdr=True;nc=ct.nodes.new('CompositorNodeComposite')
    ct.links.new(na.outputs[0],nd.inputs[0]);ct.links.new(nd.outputs[0],nc.inputs[0])
    sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=sc.render.resolution_y=res;sc.render.resolution_percentage=100
    fp=os.path.join(DIR,name+'_dn.exr');sc.render.filepath=fp;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32'
    bpy.ops.render.render(write_still=True);dn=bpy.data.images.load(fp);px=np.array(dn.pixels[:],np.float32).reshape(res,res,4)[...,:3]
    lum=(0.3*px[...,0]+0.6*px[...,1]+0.1*px[...,2])[cov];K=target/max(np.percentile(lum,75),1e-4);print('exposicao',K)
    srgb=np.clip(px*K,0,4)**(1/2.2)/2
    im=Image.fromarray((np.clip(srgb,0,1)*255+0.5).astype(np.uint8)[::-1]);buf=io.BytesIO();im.save(buf,'JPEG',quality=85);im.save(os.path.join(DIR,name+'.jpg'),quality=85)
    for m,n in tmp:m.node_tree.nodes.remove(n)
    for o in rec:o.data.uv_layers.active=o.data.uv_layers[0];o.data.uv_layers[0].active_render=True
    sc.render.engine='CYCLES';return buf.getvalue()
def export(path):
    bpy.ops.wm.save_as_mainfile(filepath=path.replace('.glb','.blend'))
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_apply=True)
