"""q.py mode view out ; mode: class | orig | port"""
import sys; from lib import *
import bpy; from mathutils import Vector
mode,out=sys.argv[1],sys.argv[2]; views=sys.argv[3:]
import os
S420='/home/user/tinkys-fw-overhaul-dev/out143/04007EF01F8AE000/Mods/romfs/Character/CD/420a/CD_420a.bfres.zst'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.render.threads_mode='FIXED'; s.render.threads=2
s.world=bpy.data.worlds.new('w'); s.world.color=(.42,.42,.45); s.view_settings.view_transform='Standard'
for xyz,e in [((-3,-4,4),2.3),((4,-1,3),1.4),((0,5,3),1.4)]:
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); s.collection.objects.link(l); l.rotation_euler=(-Vector(xyz)).to_track_quat('-Z','Y').to_euler(); l.data.energy=e; l.data.angle=.25
def img(n,a,cs):
    im=bpy.data.images.new(n,a.shape[1],a.shape[0]); px=np.ones((*a.shape[:2],4),np.float32); px[:,:,:3]=a[::-1,:,:3]/255.; im.colorspace_settings.name=cs; im.pixels.foreach_set(px.ravel()); im.update(); return im
def mat(name,bc,em,rgb=(.539,.062,0)):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; n=t.nodes['Principled BSDF']; n.inputs['Roughness'].default_value=.6
    if bc is None: n.inputs[0].default_value=(.12,.065,.045,1); return m
    a=t.nodes.new('ShaderNodeTexImage'); a.image=img(name+'b',bc,'sRGB'); t.links.new(a.outputs[0],n.inputs[0])
    e=t.nodes.new('ShaderNodeTexImage'); e.image=img(name+'e',em,'Non-Color'); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1
    t.links.new(e.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*rgb,1); t.links.new(x.outputs[2],n.inputs['Emission Color']); n.inputs['Emission Strength'].default_value=1.6; return m
def add(name,p,u,f,m):
    f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    me=bpy.data.meshes.new(name); me.from_pydata((p[:,[0,2,1]]*[1,-1,1]).tolist(),[],f.tolist()); me.update()
    uv=me.uv_layers.new(); uv.data.foreach_set('uv',(u[f.ravel()]*[1,-1]+[0,1]).astype('f').ravel()); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); s.collection.objects.link(bpy.data.objects.new(name,me))
skin=mat('skin',None,None)
if mode=='class':
    M=mat('c',np.load('b_BC.npy'),np.load('b_EM.npy'))
    for n,p,u,f,_ in B.bfres_shapes(B.zread(S420)):
        if n.startswith('Shadow') or 'Parts' in n or 'Grad' in n: continue
        add(n,p,u,f,skin if 'Body' in n else M)
else:
    M=mat('d',np.load('CD_x04_BC.npy'),np.load('CD_x04_EM.npy'))
    for n,p,u,f,_ in B.bfres_shapes(B.zread(SRC)):
        if n.startswith('Shadow') or 'Grad' in n: continue
        add(n,p,u,f,skin if 'Body' in n else M)
    if mode=='port':
        q=np.load('panel.npz'); add('panel',q['p'],q['u'],q['f'],mat('panel',np.load('CD_x04_BC.npy') if not 'bc' in q else q['bc'],np.load('CD_x04_EM.npy') if not 'em' in q else q['em']))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'
V={'front':(0,0,.98,.62),'q':(-45,-.05,.98,.62),'side':(-90,0,.98,.62),'back':(-140,0,.98,.62),'full':(-30,0,.85,1.75)}
for v in views:
    ang,x,z,sc=V[v]; a=np.radians(ang); c=Vector((x,0,z)); cam.location=c+Vector((np.sin(a)*6,-np.cos(a)*6,0)); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=sc; s.render.resolution_x=800 if v!='full' else 760; s.render.resolution_y=800 if v!='full' else 1000; s.render.filepath='/home/user/glow/%s_%s.png'%(out,v); bpy.ops.render.render(write_still=True)
