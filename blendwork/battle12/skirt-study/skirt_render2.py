"""Render Credna's outfits from the back, whole and lower back close-up: argv after --: out dir, then label=path=BCname
triples (bfres.zst). Textured from each model's own BC. Workbench, flat texture light."""
import sys
from pathlib import Path
root=Path('/home/claude'); sys.path.insert(0,str(root/'native12'))
from common import *
from audit_accents import textures,texture
import bpy, numpy as np, bfresw as B, zstandard
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=Path(a[0]); out.mkdir(parents=True,exist_ok=True); items=[x.split('=') for x in a[1:]]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='FLAT'; sh.color_type='TEXTURE'
s.view_settings.view_transform='Standard'
def load(lbl,f,bcname,offset,npz=None,spec=None):
    d=zstandard.ZstdDecompressor().decompress(Path(f).read_bytes(),max_output_size=1<<30)
    T=textures(d); print('textures',lbl,sorted(T))
    bc=texture(T[bcname]); im=bpy.data.images.new(lbl,bc.shape[1],bc.shape[0]); pix=np.ones((*bc.shape[:2],4),np.float32)
    pix[:,:,:3]=bc[::-1,:,:3]/255.; im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(pix.ravel()); im.update()
    obs=[]
    Z=np.load(npz) if npz else None
    for j,(name,p,u,fc,_) in enumerate(B.bfres_shapes(d)):
        if name.startswith('Shadow') or 'Gradation' in name: continue
        if Z is not None: p=Z[f'{spec}|{j}']
        m=bpy.data.materials.new(name); m.use_nodes=True; tr=m.node_tree; n=tr.nodes['Principled BSDF']
        t_=tr.nodes.new('ShaderNodeTexImage'); t_.image=im; tr.links.new(t_.outputs[0],n.inputs[0]); tr.nodes.active=t_
        fc=fc[(fc[:,0]!=fc[:,1])&(fc[:,1]!=fc[:,2])&(fc[:,0]!=fc[:,2])]
        mesh=bpy.data.meshes.new(name); mesh.from_pydata((p[:,[0,2,1]]*[1,-1,1]).tolist(),[],fc.tolist()); mesh.update()
        uv=mesh.uv_layers.new(); uv.data.foreach_set('uv',(u[fc.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
        mesh.materials.append(m); o=bpy.data.objects.new(lbl+':'+name,mesh); bpy.context.collection.objects.link(o); o.location.x=offset; obs.append(o)
    return obs
G={}
for k,it in enumerate(items): G[it[0]]=load(it[0],it[1],it[2],0,*(it[3:5] if len(it)>3 else ()))
bpy.ops.object.camera_add(); cam=s.camera=bpy.context.object; cam.data.type='ORTHO'
VIEWS={'back':(180,0.0),'backhigh':(180,25.0)}
for lbl,obs in G.items():
    for o in bpy.data.objects:
        if o.type=='MESH': o.hide_render=o not in obs
    cx=float(np.mean([np.mean([v.co.x for v in o.data.vertices]) for o in obs if 'Keep' in o.name]))
    for close,(zc,sc_,ry) in {'skirt':(0.72,1.05,900)}.items():
        for v,(az,el) in VIEWS.items():
            r=np.radians(az); e=np.radians(el); c=Vector((cx,0,zc))
            cam.data.ortho_scale=sc_; s.render.resolution_x=760; s.render.resolution_y=ry
            cam.location=c+Vector((np.sin(r)*np.cos(e)*6,-np.cos(r)*np.cos(e)*6,np.sin(e)*6)); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
            s.render.filepath=str(out/f'{lbl}_{close}_{v}.png'); bpy.ops.render.render(write_still=True)
print('SKIRT rendered')
