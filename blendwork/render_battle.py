import sys,os
from pathlib import Path
root=Path('/home/claude')
sys.path.insert(0,str(root/'native12'))
from common import *
from audit_accents import textures,texture
import bpy, numpy as np, bfresw as B
from mathutils import Vector
args=['atelier','x04','x07','x06']
dest=work/(work/'latest.txt').read_text().strip()/'Mods'
out=work/'studio'
out.mkdir(exist_ok=True)
import bfresw as B
def asset(k,e='bfres'):
 rel='romfs/Character/CD/'+k+'/CD_'+k+'.'+e+'.zst'
 return decode(next((d/rel) for d in (work/'atelier/Mods',dest,native,old,base) if (d/rel).exists()).read_bytes())

def body(k,offset):
 d=asset(k)
 T=textures(d)
 bc=texture(T['CD_'+k+'_BC'])
 im=bpy.data.images.new(k,bc.shape[1],bc.shape[0])
 pix=np.ones((*bc.shape[:2],4),np.float32)
 pix[:,:,:3]=(bc[::-1]/255.)**1.85
 im.colorspace_settings.name='Non-Color'
 im.pixels.foreach_set(pix.ravel());im.update()
 if k in args[1:]:
  emit=bpy.data.images.new(k+' incandescence',bc.shape[1],bc.shape[0])
  emit.colorspace_settings.name='Non-Color'
  pix[:,:,:3]=texture(T['CD_'+k+'_EM'])[::-1]/255.
  emit.pixels.foreach_set(pix.ravel());emit.update()
  mat=B.matb_parse(asset(k,'matb')[:-56])['mats'][1]
  hue=next(v for key,v,_ in mat['params'] if key==b'EmissionColor')
 for name,p,u,f,_ in B.bfres_shapes(d):
  if name.startswith('Shadow') or ('PartsA' in name and k!='414a') or 'Gradation' in name:continue
  skin='Mat_Body' in name
  m=bpy.data.materials.new(name);m.use_nodes=True
  tr=m.node_tree
  n=tr.nodes['Principled BSDF']
  n.inputs['Roughness'].default_value=.58
  if skin:n.inputs[0].default_value=(.59,.37,.28,1)
  else:
   img=tr.nodes.new('ShaderNodeTexImage');img.image=im
   tr.links.new(img.outputs[0],n.inputs[0])
   if k in args[1:]:
    em=tr.nodes.new('ShaderNodeTexImage');em.image=emit
    n.inputs['Emission Color'].default_value=tuple(hue)+(1.,)
    gain=tr.nodes.new('ShaderNodeMath');gain.operation='MULTIPLY';gain.inputs[1].default_value=5.
    tr.links.new(em.outputs[0],gain.inputs[0]);tr.links.new(gain.outputs[0],n.inputs['Emission Strength'])
  mesh=bpy.data.meshes.new(name)
  mesh.from_pydata((p[:,[0,2,1]]*[1,-1,1]).tolist(),[],f.tolist())
  mesh.update()
  if not skin:
   uv=mesh.uv_layers.new()
   uv.data.foreach_set('uv',(u[f.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
  mesh.materials.append(m)
  obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);obj.location.x=offset
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=True
s.world=bpy.data.worlds.new('stage');s.world.color=(.24,.26,.30)
s.view_settings.view_transform='Standard'
s.render.resolution_x=1800;s.render.resolution_y=800

for xyz,energy in [((-2,-4,5),2.1),((4,1,3),1.25)]:
 bpy.ops.object.light_add(type='SUN',location=xyz)
 l=bpy.context.object;l.rotation_euler=(-Vector(xyz)).to_track_quat('-Z','Y').to_euler();l.data.energy=energy;l.data.angle=.25
bpy.ops.object.camera_add(location=(0,-6,.93))
cam=s.camera=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=5.35
def caption(msg,x,z,size,color):
 bpy.ops.object.text_add(location=(x,-1,z),rotation=(np.pi/2,0,0))
 o=bpy.context.object;o.name='Label'
 o.data.body=msg;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=size
 mat=bpy.data.materials.new('Type')
 mat.use_nodes=True;t=mat.node_tree
 n=t.nodes.new('ShaderNodeEmission');n.inputs[0].default_value=(*color,1.)
 t.links.new(n.outputs[0],t.nodes.get('Material Output').inputs[0])
 o.data.materials.append(mat)
for title,models,labels in [
 ('Battle',['x04','x07','x06'],['MARS','KALLA','CREDNA']),
 ('Mars',['004','420a','x04'],['PERSONAL','BLADE','MARS   /   BATTLE']),
 ('Kalla',['007','419a','x07'],['PERSONAL','APSARAS','KALLA   /   BATTLE']),
 ('Credna',['006','414a','x06'],['PERSONAL','ETERNAL','CREDNA   /   BATTLE'])]:
 for obj in list(s.objects):
  if obj.type in ('MESH','FONT'):bpy.data.objects.remove(obj,do_unlink=True)
 for i,k in enumerate(models):
  x=(i-1)*1.72
  body(k,x)
  caption(labels[i],x,-.082,.066,(1,.815,.544) if title=='Battle' or i==2 else (.65,.74,.81))
 cam.location.y=-6
 cam.rotation_euler=(Vector((0,0,.93))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_y=766
 s.render.filepath=str(out/(title+'.png'));bpy.ops.render.render(write_still=True)
