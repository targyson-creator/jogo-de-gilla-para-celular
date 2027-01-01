import bpy, os, math
from mathutils import Vector
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'backrooms.blend'))
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False
sc.render.resolution_x = 640; sc.render.resolution_y = 380
for m in bpy.data.materials:
    b = m.node_tree.nodes.get('Principled BSDF')
    if m.name in ('luz', 'lustre') and b: b.inputs['Emission Strength'].default_value = 12
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c; cam.lens = 18
G = lambda x, y, z: Vector((x, -z, y))
def shot(n, p, t):
    c.location = G(*p); c.rotation_euler = (G(*t)-G(*p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(OUT, 'r_'+n+'.png'); bpy.ops.render.render(write_still=True)
shot('lab', (0, 1.5, 17), (0, 1.3, 6))
shot('esc', (11, 1.7, -15), (22, 0.9, -25))
shot('ouro', (-15, 1.6, -19), (-24, 1.6, -26))
shot('fosso', (-15, 1.6, 15), (-24, -1.2, 24))
shot('atrio', (-5.5, 1.6, -5.5), (4, 3.5, 4))
