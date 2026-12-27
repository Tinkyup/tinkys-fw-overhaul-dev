"""mesh_check.py CD_003 OUT.pkl SKILLS : the asset check of the blender-asset-qa skill on them (Python with bpy; SKILLS: the folder of the unpacked skills). Not meant for these parts: zero-area UV (rims), UV overlap (left and right share the picture), lowest point"""
import sys,pickle,json,bpy,numpy as np
sys.path.insert(0,sys.argv[3]+'/blender-asset-qa/scripts');import qa_check
m=sys.argv[1];d=pickle.load(open(sys.argv[2],'rb'))
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
mat=bpy.data.materials.new('own');N=[]
for i,(n,P,F,uv,Nn) in enumerate(d['parts']):
    F=np.asarray(F);u,ix=np.unique(np.round(P,6),axis=0,return_inverse=True);ix=ix.ravel();f=ix[F];ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);f,F=f[ok],F[ok]
    me=bpy.data.meshes.new(n);me.from_pydata([(p[0],-p[2],p[1]) for p in u.tolist()],[],f.tolist());l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',(np.asarray(uv)[F.ravel()]/2048).astype(np.float32).ravel());me.materials.append(mat);me.validate();ob=bpy.data.objects.new(f'{i:02}_{n}',me);bpy.context.scene.collection.objects.link(ob);N.append(ob.name)
r=qa_check.run(objects=N,profile='game');print('##',m,r['pass']);
for k in('errors','warnings'):
    for x in r[k]:print(' ',k[:4],str(x)[:230])
