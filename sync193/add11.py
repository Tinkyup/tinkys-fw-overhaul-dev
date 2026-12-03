import sys,struct,json; sys.path.insert(0,'/home/claude/save143'); sys.path.insert(0,'/home/claude/sync193')
from rl import *
import sync
SLOT=2
KEYS=['アンナ','アスワン','アウロラ','セントリオン','クレール','ジュラ','カーラ','クラプカ','マーズ','スミルノス','タホウニア']
def run(dst,srcsave,out):
    SRC=sync.source_units(srcsave)
    raw=open(dst,'rb').read(); q=bytearray(core.unpack(raw)); log=[]
    for k in KEYS:
        pid=core.id_hash('PID_'+k)
        f,T,i,ks,L=route_lists(q); ro=L[SLOT]; slot=ks[SLOT]; N=T.nodes
        if pid in {u.person for u in ro}: log.append((k,'already')); continue
        if pid not in SRC: log.append((k,'not in source')); continue
        sT,node=SRC[pid]; at=ro[-1].end; cnt_at=N[slot].start+5
        assert q[cnt_at]==len(ro) and q[N[slot].start+4]==0x10 and q[cnt_at+1]==0
        q=bytearray(T.splice(slot,at,0,sT.copy_object(node,at))); q[cnt_at]=len(ro)+1
        f,T,i,ks,L=route_lists(q); u=[x for x in L[SLOT] if x.person==pid][0]
        t=core.tail_at(q,u.start,u.end); q[t-9]=0
        g=core.gear(core.SaveFile(q),u)
        if g and g.legion: q[t-10-15]=0
        log.append((k,'added',len(L[SLOT])))
    o=core.pack(raw,q); assert core.hashes_match(o); open(out,'wb').write(o)
    for l in log: print(' ',l)
if __name__=='__main__': run(*sys.argv[1:4])
