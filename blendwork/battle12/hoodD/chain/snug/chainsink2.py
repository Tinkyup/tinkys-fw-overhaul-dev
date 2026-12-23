"""Chain sink check with tracked anchors (CLIP, EVERY; file = the blend opened). chainsink.py compares each vertex's side
against whatever cloth face is nearest in that frame, and skips vertices farther than 3 cm at rest; a chain lying close
to the cloth then counts many side flips that are only the nearest face changing. Here each chain vertex (every 2nd)
gets, at rest, its nearest point on each surface within 3 cm as (triangle, barycentric); in each frame that same cloth
point and its face normal are rebuilt from the posed mesh and the vertex's signed distance along that normal is taken.
Sunk = within 1 mm, or on the other side than at rest. Per surface: mean / max sunk vertices per frame, frames with
any; plus per piece totals. Prints one SINK2 line."""
import collections
src=open('/home/claude/deliver195/native12/credna-hood/blender/chainsink.py',encoding='utf-8').read().split("for f in range(0,len(Z['names'])")[0]
exec(src)
def surf(M,key):
    ap=[];at=[]
    if key=='hood': return M[NAMES[0]][0],M[NAMES[0]][1]
    if key=='body': return M[NAMES[1]][0],M[NAMES[1]][1]
    sel=key=='pauldron'
    for nm in NAMES[2:]:
        Pm,t=M[nm]; o=len(ap); ap+=list(Pm); at+=[tuple(o+i for i in x) for x,s in zip(t,SPL[nm]) if s==sel]
    return np.array(ap),at
Ps=P0[::2]; ls=lab[::2]; ANC={}
for key,b in B0.items():
    V,Tt=surf(M0,key); an=[]
    for p in Ps:
        q,nn,ti,dist=b.find_nearest(Vector(p),0.03)
        if q is None: an.append(None); continue
        A=V[list(Tt[ti])]; v0,v1=A[1]-A[0],A[2]-A[0]; v2=np.array(q[:])-A[0]; d00,d01,d11=v0@v0,v0@v1,v1@v1
        den=d00*d11-d01*d01; b1=(d11*(v2@v0)-d01*(v2@v1))/den; b2=(d00*(v2@v1)-d01*(v2@v0))/den
        nrm=np.cross(v0,v1); nrm/=np.linalg.norm(nrm); s0=np.sign((p-q[:])@nrm) or 1
        an.append((ti,np.array([1-b1-b2,b1,b2]),s0))
    ANC[key]=an
cnt={k:[] for k in ANC}; per=collections.Counter()
for f in range(0,len(Z['names']),int(os.environ.get('EVERY','2'))):
    pose(Z['D'][f].astype(float),JI); M=meshes(); P=M[NAMES[0]][0][T][::2]
    for key,an in ANC.items():
        V,Tt=surf(M,key); n=0
        for j,a in enumerate(an):
            if a is None: continue
            ti,bc,s0=a; A=V[list(Tt[ti])]; q=bc@A; nrm=np.cross(A[1]-A[0],A[2]-A[0]); nrm/=np.linalg.norm(nrm)
            d=(P[j]-q)@nrm*s0
            if d<0.001: n+=1; per[(key,int(ls[j]))]+=1
        cnt[key].append(n)
print('SINK2 %s %-24s '%(os.path.basename(bpy.data.filepath),clip)+' '.join('%s mean %.2f max %d frames %d/%d'%(k.replace(' ','_'),np.mean(v),max(v),sum(x>0 for x in v),len(v)) for k,v in cnt.items())+' PER '+';'.join('%s:%d:%d'%(k[0].replace(' ','_'),k[1],v) for k,v in per.most_common(12)),flush=True)
