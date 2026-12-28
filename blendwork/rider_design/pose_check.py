"""The clothing check of the blender-clothing skill (garment.penetration) on the finished outfits as they sit on their mounts: skin that comes through the cloth.
python3 pose_check.py dump OUT.pkl DIR CD_... : legs and cloth in the poses of POSES;   python (with bpy) pose_check.py check SKILLS OUT.pkl..."""
import sys,pickle,numpy as np
POSES=(('CD_286','IdleLoop',.3),('CD_283','IdleLoop',.3),('CD_290','IdleLoop',.3))
def dump(out,d,ids):
    import re
    from view import outfit,ride
    R=[]
    for m in ids:
        b=outfit(m,'%s/%s.zst'%(d,m));sk=np.array(['Mat_Body' in n for n,k in b.parts])[b.shp] if len(b.shp)==len(b.V) else np.repeat([('Mat_Body' in n) for n,k in b.parts],[k for n,k in b.parts])
        n=len(b.V);sk=sk[:n] if len(sk)>=n else np.r_[sk,np.zeros(n-len(sk),bool)];y=b.V[:,1];x=abs(b.V[:,0]);leg=sk&(y>.10)&(y<1.02)&(x<.26)
        for arm,cn,fr in POSES:
            V,M,c=ride(b,m,arm,cn,fr);F=np.asarray(b.F);R.append((m,arm,np.asarray(V,np.float32),F[leg[F].all(1)],F[(~sk[F]).all(1)],b.V.astype(np.float32)))
    pickle.dump(R,open(out,'wb'))
def check(skills,files):
    sys.path.insert(0,skills+'/blender-clothing/scripts');import bpy,garment
    for f in files:
        for m,arm,V,B,C,V0 in pickle.load(open(f,'rb')):
            for o in list(bpy.data.objects):bpy.data.objects.remove(o)
            ob=[]
            for n,F in(('leg',B),('cloth',C)):
                if not len(F):continue
                i=np.unique(F);r=np.full(len(V),-1);r[i]=np.arange(len(i));u,w=np.unique(V[i].round(5),axis=0,return_inverse=True);f_=w.ravel()[r[F]];f_=f_[(f_[:,0]!=f_[:,1])&(f_[:,1]!=f_[:,2])&(f_[:,0]!=f_[:,2])]
                me=bpy.data.meshes.new(n);me.from_pydata([(a,-c,b) for a,b,c in u.tolist()],[],f_.tolist());me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);ob.append(o)
            if len(ob)<2:print(m,arm,'no bare legs' if not len(B) else 'no cloth');continue
            bpy.context.view_layer.update();r=garment.penetration(ob[1],ob[0],reach=.025);print(m,arm,'covered',r['covered_verts'],'poke',r['poke_verts'],'worst %.0f mm'%(1000*r['poke_max_m']),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='dump':dump(sys.argv[2],sys.argv[3],sys.argv[4:])
    else:check(sys.argv[2],sys.argv[3:])
