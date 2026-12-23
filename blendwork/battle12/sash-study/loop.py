import sys,numpy as np,zstandard,collections
sys.path.insert(0,'/home/claude/native12')
from divine import read
import armour as A
d=zstandard.ZstdDecompressor().decompress(open('/home/claude/deliver195/native12/sash-study/before/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
nm,p,tex,t,a=A.bfres_shapes(d)[0]
# weld by position to see real holes (split seams share positions)
key=np.round(p,5); _,wid,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
tw=inv[t]; e=np.sort(np.r_[tw[:,[0,1]],tw[:,[1,2]],tw[:,[2,0]]],1)
cnt=collections.Counter(map(tuple,e)); bnd=[k for k,v in cnt.items() if v==1]
P=p[wid]
reg=[(a_,b_) for a_,b_ in bnd if all(0.0<P[x][0]<0.2 and 1.05<P[x][1]<1.5 and P[x][2]>0.02 for x in (a_,b_))]
print('open edges after welding by position, in the front-chest region: %d'%len(reg))
adj=collections.defaultdict(list)
for a_,b_ in reg: adj[a_].append(b_); adj[b_].append(a_)
seen=set()
for s0 in adj:
    if s0 in seen: continue
    comp=[];st=[s0]
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x); comp.append(x); st+=adj[x]
    Q=P[comp]; print(' loop %d verts bbox %s %s'%(len(comp),np.round(Q.min(0),3),np.round(Q.max(0),3)))
