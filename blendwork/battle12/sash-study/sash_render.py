"""Render Mars's special outfit CD_x04 before | after the sash removal: front, three-quarter left, three-quarter
right, back, plus a chest close-up. Textured dress from the model's own CD_x04_BC; body textured with the
model's body texture when it has one (named in the log), else flat skin. Cycles. argv after --: out dir."""
import sys
from pathlib import Path
root=Path('/home/claude'); sys.path.insert(0,str(root/'native12'))
from common import *
from audit_accents import textures,texture
import bpy, numpy as np, bfresw as B, zstandard
from mathutils import Vector
import os
GAME=os.environ.get('SKIN')=='game'
# game: Mat_Body BaseColorMultiplier0 and ChangeColorG0 from CD_x04.matb (linear), used as plain multipliers
SKIN=(0.1441,0.0931,0.0742,1) if GAME else (.75,.52,.40,1); TAT=(0.2817,0.1966,0.1617,1) if GAME else (.08,.03,.02,1)
S=Path(__file__).parent; out=Path(sys.argv[sys.argv.index('--')+1])
def load(k,f,offset):
    d=zstandard.ZstdDecompressor().decompress(f.read_bytes(),max_output_size=1<<30)
    T=textures(d); print('textures',sorted(T))
    def img(name):
        bc=texture(T[name]); im=bpy.data.images.new(k+name,bc.shape[1],bc.shape[0]); pix=np.ones((*bc.shape[:2],4),np.float32)
        pix[:,:,:3]=(bc[::-1,:,:3]/255.)**1.85; im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(pix.ravel()); im.update(); return im
    dress=img('CD_x04_BC')
    from PIL import Image as _I
    def png(f):
        a=np.asarray(_I.open(str(S/f)).convert('RGB')); im=bpy.data.images.new(f,a.shape[1],a.shape[0]); px=np.ones((*a.shape[:2],4),np.float32)
        px[:,:,:3]=(a[::-1]/255.)**(1.85 if 'BC' in f else 1.0); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(px.ravel()); im.update(); return im
    skinbc=png('skin_BC.png'); skincm=png('skin_CM.png')
    for name,p,u,fc,_ in B.bfres_shapes(d):
        if name.startswith('Shadow') or 'Gradation' in name: continue
        skin='Mat_Body' in name
        m=bpy.data.materials.new(name); m.use_nodes=True; tr=m.node_tree; n=tr.nodes['Principled BSDF']; n.inputs['Roughness'].default_value=.58
        if not skin:
            t_=tr.nodes.new('ShaderNodeTexImage'); t_.image=dress; tr.links.new(t_.outputs[0],n.inputs[0])
        else:
            b_=tr.nodes.new('ShaderNodeTexImage'); b_.image=skinbc; c_=tr.nodes.new('ShaderNodeTexImage'); c_.image=skincm
            tint=tr.nodes.new('ShaderNodeMix'); tint.data_type='RGBA'; tint.blend_type='MULTIPLY'; tint.inputs[0].default_value=1
            tr.links.new(b_.outputs[0],tint.inputs[6]); tint.inputs[7].default_value=SKIN
            sep=tr.nodes.new('ShaderNodeSeparateColor'); tr.links.new(c_.outputs[0],sep.inputs[0])
            mix=tr.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; tr.links.new(sep.outputs[1],mix.inputs[0])
            tr.links.new(tint.outputs[2],mix.inputs[6]); mix.inputs[7].default_value=TAT
            tr.links.new(mix.outputs[2],n.inputs[0])
        # drop degenerate triangles (the removed sash)
        fc=fc[(fc[:,0]!=fc[:,1])&(fc[:,1]!=fc[:,2])&(fc[:,0]!=fc[:,2])]
        mesh=bpy.data.meshes.new(name); mesh.from_pydata((p[:,[0,2,1]]*[1,-1,1]).tolist(),[],fc.tolist()); mesh.update()
        uv=mesh.uv_layers.new(); uv.data.foreach_set('uv',(u[fc.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
        mesh.materials.append(m); o=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(o); o.location.x=offset
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True
s.world=bpy.data.worlds.new('w'); s.world.color=(.24,.26,.30); s.view_settings.view_transform='Standard'
for xyz,e in [((-2,-4,5),2.1),((4,1,3),1.25),((0,5,3),1.0)]:
    bpy.ops.object.light_add(type='SUN',location=xyz); l=bpy.context.object; l.rotation_euler=(-Vector(xyz)).to_track_quat('-Z','Y').to_euler(); l.data.energy=e; l.data.angle=.25
load('b',S/'before/CD_x04.bfres.zst',-0.6); load('a',S/'after/CD_x04.bfres.zst',0.6)
bpy.ops.object.camera_add(); cam=s.camera=bpy.context.object; cam.data.type='ORTHO'
VIEWS={'front':0,'threequarter-left':-45,'threequarter-right':45,'back':180}
for close in (False,True):
    for v,a in VIEWS.items():
        for side,x in (('before',-0.6),('after',0.6)):
            r=np.radians(a); c=Vector((x,0,1.30 if close else .93))
            cam.data.ortho_scale=.62 if close else 2.1
            s.render.resolution_x=700; s.render.resolution_y=700 if close else 1000
            cam.location=c+Vector((np.sin(r)*6,-np.cos(r)*6,0)); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
            s.render.filepath=str(out/('%s%s_%s.png'%('close_' if close else '',v,side))); bpy.ops.render.render(write_still=True)
