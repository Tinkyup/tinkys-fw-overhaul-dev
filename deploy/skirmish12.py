"""Skirmishes: every world-map enemy force gets at least 12 members, and every encounter map has 12 enemy slots per side."""
from lib import *
from build import parse,fp,lenient,apply
import lib,collections,glob
N=12; log=[]
# ---------- A. Gmap.bin 勢力 (種類 1): メンバー -> 12 by cycling the force's own members (leader kept first)
K=IsFile(open(path('Gmap.bin'),'rb').read()); S=Schema(K)
i=[x for x in S.inst if x['name']=='勢力'][0]; t=S.types[i['type']]; F={f[0]:f for f in t['fields']}
ch=collections.Counter()
for r in range(i['count']):
    o=i['rows']+t['rs']*r
    if K.data[o+F['種類'][3]]!=1: continue
    a=o+F['メンバー'][3]; n,es=struct.unpack_from('<HH',K.data,a)
    if n==0 or n>=N: continue
    assert es==16
    arr=K.ptr[a+8][1]; mem=[K.ptr[arr+es*k] for k in range(n)]
    order=mem+[mem[1+(k%(n-1))] if n>1 else mem[0] for k in range(N-n)]
    new=K.append(bytes(es*N))
    for k,v in enumerate(order): K.ptr[new+es*k]=v
    struct.pack_into('<HH',K.data,a,N,es); K.set_ptr(a+8,('d',new)); ch[n]+=1
open(lib.M+'Gmap.bin','wb').write(K.encode()); log.append('Gmap.bin forces extended to %d members: %s'%(N,dict(ch)))
# ---------- B. encounter maps: Enemy1/Enemy2 6 -> 12 slots
bm=bfmap(); done=0; short=[]
for f in sorted(glob.glob(V+'Dispos/Tr*E_*.bin')):
    d=os.path.basename(f)[:-4]
    if d not in bm: log.append('%s: not in BattleField, skipped'%d); continue
    tn,sub=bm[d]; g,(sx,sz_),(ox,oz),has=grid(tn,sub)
    inner=lambda c: min(c[0]-ox,c[1]-oz,ox+sx-1-c[0],oz+sz_-1-c[1])>=1
    K=IsFile(open(f,'rb').read()); t,rs,F,gr=parse(K); G=lambda o,n: cell(K,o,F[n])
    pos={nm:[(G(o,'配置X'),G(o,'配置Z')) for o in rows] for nm,lo,rows in gr if nm!='配置'}
    taken={c for v in pos.values() for c in v}
    players=[c for nm,v in pos.items() if nm.startswith('Player') for c in v]
    pl=[]
    for nm in ('Enemy1','Enemy2'):
        if nm not in pos: continue
        cur=pos[nm]; need=N-len(cur)
        if need<=0: continue
        pd=lambda c: min(max(abs(c[0]-p[0]),abs(c[1]-p[1])) for p in players) if players else 99
        base=min(3,min(pd(c) for c in cur))
        seeds=[c for c in cur if lenient(g,c)]; dist={c:0 for c in seeds}; q=list(seeds)
        while q:
            c=q.pop(0)
            for dd in ((1,0),(-1,0),(0,1),(0,-1)):
                n2=(c[0]+dd[0],c[1]+dd[1])
                if n2 not in dist and n2 in g and inner(n2) and lenient(g,n2) and dist[c]<7: dist[n2]=dist[c]+1; q.append(n2)
        cx=sum(c[0] for c in cur)/len(cur); cz=sum(c[1] for c in cur)/len(cur)
        cands=sorted((dd,abs(c[0]-cx)+abs(c[1]-cz),c) for c,dd in dist.items() if dd>0 and valid(g,c) and c not in taken and pd(c)>=base)
        adds=[]
        for dd,_,c in cands:
            if len(adds)==need: break
            adds.append(c); taken.add(c)
        if len(adds)<need: short.append((d,nm,len(cur)+len(adds)))
        pl.append((nm,{},adds,0,[]))
    apply(K,pl); open(lib.M+'Dispos/%s.bin'%d,'wb').write(K.encode()); done+=1
    t,rs,F,gr=parse(IsFile(open(lib.M+'Dispos/%s.bin'%d,'rb').read()))
log.append('encounter maps written: %d; groups short of %d: %s'%(done,N,short))
print('\n'.join(log))
