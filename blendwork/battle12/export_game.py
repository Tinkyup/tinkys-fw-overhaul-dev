"""Export the rigged pieces in each approved battle scene, excluding preview weapons."""
import sys,json,bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from prepare import FITS,verify
from credna_plate import keep_fitted
to=Path(sys.argv[sys.argv.index('--')+1]).resolve()
to.mkdir(exist_ok=True,parents=True)
def extract(obj,lod):
    if lod:
        dec=obj.modifiers.new('Distance','DECIMATE')
        dec.ratio=[1,.78,.53,.29,.13][lod]
        dec.use_collapse_triangulate=True
        bpy.context.view_layer.update()
        mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    else:
        mesh=obj.data
    assert all(len(f.vertices)==3 for f in mesh.polygons)
    mesh.calc_tangents(uvmap=mesh.uv_layers.active.name)
    f=np.array([p.vertices[:] for p in mesh.polygons],dtype='i4')
    uv=np.array([r.uv[:] for r in mesh.uv_layers.active.data],dtype='f4')
    # Preserve the original face corners including any atlas seam in the reduced meshes.
    pairs=np.c_[f.ravel(),uv]
    _,head,rev=np.unique(pairs,axis=0,return_index=True,return_inverse=True)
    ii=f.ravel()[head]
    def vec(values):
        q=np.array(values,'f4')[:,[0,2,1]]
        q[:,2]*=-1
        return q
    p=vec([v.co[:] for v in mesh.vertices])[ii]
    n=vec([v.normal[:] for v in mesh.loops])[head]
    t=vec([v.tangent[:] for v in mesh.loops])[head]
    sign=np.array([v.bitangent_sign for v in mesh.loops])[head]
    idx=np.zeros((len(mesh.vertices),4),'i4')
    wt=np.zeros(idx.shape,'f4')
    for v in mesh.vertices:
        for j,(a,b) in enumerate(sorted([(g.weight,g.group) for g in v.groups if g.weight>0],reverse=True)[:4]):
            idx[v.index,j]=b
            wt[v.index,j]=a
    w=wt[ii]
    assert np.all(w.sum(1)>.1)
    w/=w.sum(1)[:,None]
    src=np.array([v.value for v in mesh.attributes['fw_vertex'].data])[ii]
    u=uv[head].copy()
    u[:,1]=1-u[:,1]
    result=dict(p=p,n=n,t=t,sign=sign,uv=u,f=rev.reshape(-1,3).astype('i4'),i=idx[ii],w=w,src=src)
    if lod:obj.modifiers.remove(dec)
    return result
for name,(k,*_) in FITS.items():
    if '--credna' in sys.argv and name!='Credna':continue
    if '--kalla' in sys.argv and name!='Kalla':continue
    path=root/(name+'.blend')
    verify(name,path)
    folder=to/k
    folder.mkdir(exist_ok=True)
    for im in bpy.data.images:
        if im.packed_file and im.name.startswith((name,'CD_004')):
            assert Path(im.name).name==im.name and im.name.endswith('.png')
            (folder/im.name).write_bytes(im.packed_file.data)
    parts=[]
    # Append the fitted layer and its trim after the original five meshes.
    order={'Kalla • Apsaras middle skirt':1,'Kalla • Leaf garlands':2,'Kalla • Apsaras hip jewels':3}
    for obj in sorted(bpy.data.collections['Battle'].objects, key=lambda ob: order.get(ob.name,0)):
        if obj.type!='MESH':continue
        inf=dict(object=obj.name,source=obj['source_asset'][3:],shape=obj['source_shape'],material=obj.active_material.name,groups=list(obj.vertex_groups.keys()))
        for lod in range(5):
            # Keep the fitted edge and fine enamel borders across distance switches.
            data=full if lod and obj.name in order else extract(obj,lod)
            if lod==0:
                assert len(data['f'])==len(obj.data.polygons)
                full=data
            elif name=='Credna' and inf['source']=='414a' and inf['shape'] in (2,3):
                data=keep_fitted(full,data,inf['shape'])
            np.savez(folder/f'{len(parts)}.{lod}.npz',**data)
        parts.append(inf)
    (folder/'parts.json').write_text(json.dumps(parts,indent=2))
    print(k,'exported',flush=True)
