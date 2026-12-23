src=open('/home/claude/deliver195/native12/credna-hood/blender/chainsink.py',encoding='utf-8').read()
src=src.split("for f in range(0,len(Z['names'])")[0]
exec(src)
import collections
def report(tag,M,P):
    B=bvhs(M); out={}
    for key,b in B.items():
        c=collections.Counter(); c2=collections.Counter()
        for j,p in enumerate(P[::2]):
            q,nn,_,dist=b.find_nearest(Vector(p),0.03)
            if q is None: continue
            sd=np.sign((Vector(p)-q).dot(nn))
            if dist<0.001: c[int(lab[::2][j])]+=1
            elif SIDE[key][j]!=0 and sd!=SIDE[key][j]: c2[int(lab[::2][j])]+=1
        out[key]=(dict(c),dict(c2))
    h=collections.Counter()
    pb=rig.pose.bones['Jnt_C_Spine2']; Rb=np.array(rig.matrix_world.to_3x3())@np.array(pb.matrix.to_3x3())@np.linalg.inv(np.array(pb.bone.matrix_local.to_3x3()))
    for az in (0,40,-40):
        a=np.radians(az); dv=Vector(Rb@np.array([np.sin(a)*np.cos(np.radians(15)),np.cos(a)*np.cos(np.radians(15)),np.sin(np.radians(15))]))
        for p,l in zip(P[SH][::2],lab[SH][::2]):
            if B['hood'].ray_cast(Vector(p)+dv*0.001,dv,0.5)[0] is not None: h[int(l)]+=1
    print('DIAG',tag,out,'shellhood',dict(h),flush=True)
report('rest',M0,P0)
for f in (int(os.environ.get('F','14')),):
    pose(Z['D'][f].astype(float),JI); M=meshes(); report('f%d'%f,M,M[NAMES[0]][0][T])
