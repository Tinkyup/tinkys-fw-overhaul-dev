"""Sharp creases (dihedral) and stored-normal jumps on the front-torso skin, staged CD_x04 vs vanilla CD_004, LOD0."""
import sys,numpy as np,zstandard,collections
sys.path.insert(0,'/home/claude/native12')
from divine import read
import armour as A
Z=zstandard.ZstdDecompressor()
def run(tag,f):
    nm,p,u,t,a=A.bfres_shapes(Z.decompress(open(f,'rb').read(),max_output_size=1<<30))[0]
    key=np.round(p,4); _,wid,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    tw=inv[t]; P=p[wid]
    fn=np.cross(P[tw[:,1]]-P[tw[:,0]],P[tw[:,2]]-P[tw[:,0]]); ar=np.linalg.norm(fn,axis=1); fn/=np.maximum(ar,1e-12)[:,None]
    E=collections.defaultdict(list)
    for i,tri in enumerate(tw):
        for j in range(3): E[tuple(sorted((tri[j],tri[(j+1)%3])))].append(i)
    out=[]
    for (a_,b_),fs in E.items():
        m=(P[a_]+P[b_])/2
        if not (0.0<m[0]<0.15 and 1.10<m[1]<1.40 and m[2]>0.05): continue
        if len(fs)==2:
            ang=np.degrees(np.arccos(np.clip(fn[fs[0]]@fn[fs[1]],-1,1)))
            out.append((ang,m,np.linalg.norm(P[a_]-P[b_]),ar[fs].min()/2))
        elif len(fs)>2: out.append((999,m,0,0))
    out.sort(key=lambda r:-r[0])
    print(tag,'edges in band region',len(out),'over 35 deg:',sum(r[0]>35 for r in out),'non-manifold:',sum(r[0]==999 for r in out))
    for r in out[:12]: print('   %.0f deg at %s len %.4f min tri area %.2e'%(r[0],np.round(r[1],3),r[2],r[3]))
run('vanilla CD_004','/mnt/user-data/uploads/131072/romfs/Character/CD/004/CD_004.bfres.zst')
run('staged CD_x04','/home/claude/deliver195/native12/sash-study/before/CD_x04.bfres.zst')
