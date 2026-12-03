import sys,struct,shutil; sys.path.insert(0,'.')
from rl import *
NAMES=('アンナ','アスワン','アウロラ','セントリオン','クレール','ジュラ','カーラ','クラプカ','マーズ','スミルノス','タホウニア')
PIDS=[core.id_hash('PID_'+n) for n in NAMES]
def register(q,label,LOG):
    q=bytearray(q)
    if route_lists(q) is None:
        LOG.append((label,'no Part 2 roster in this copy (restart snapshot) - left as is')); return bytes(q)
    for pid in PIDS:
        f,T,i,ks,L=route_lists(q); N=T.nodes; slot=ks[2]; ro=L[2]
        if pid in {u.person for u in ro}: continue
        pool=f.block('UnitPool')
        src=[s for s in T._u_starts if pool.start<=s<pool.end and core.SaveUnit.read(f,s).person==pid]
        if not src: LOG.append((label,'not in army',un(pid))); continue
        node=T.node_at(src[0]); assert node>=0
        at=ro[-1].end; cnt_at=N[slot].start+5
        assert q[cnt_at]==len(ro) and q[N[slot].start+4]==0x10 and q[cnt_at+1]==0
        new=T.splice(slot,at,0,T.copy_object(node,at))
        new[cnt_at]=len(ro)+1
        q=bytearray(new)
    f,T,i,ks,L=route_lists(q)
    names={u.person for u in L[2]}
    LOG.append((label,'roster',len(L[2]),'count byte',q[T.nodes[ks[2]].start+5],'missing',[un(x) for x in PIDS if x not in names]))
    return bytes(q)
def run(src,dst):
    raw=open(src,'rb').read(); assert core.hashes_match(raw); p=bytearray(core.unpack(raw)); LOG=[]
    for M in sorted(embeds(p),reverse=True):
        size=struct.unpack_from('<I',p,M+4)[0]; assert struct.unpack_from('<I',p,M-4)[0]==size+32
        if route_lists(bytearray(p[M+32:M+32+size])) is None:
            LOG.append(('snapshot@%d'%M,'no Part 2 roster in this copy - unchanged')); continue
        q=bytearray(register(p[M+32:M+32+size],'snapshot@%d'%M,LOG))
        while len(q)&3: q.append(0)
        hdr=bytearray(p[M:M+32]); struct.pack_into('<I',hdr,4,len(q))
        T=core.SaveTree.read(p); leaf=T.node_at(M-8); nd=T.nodes[leaf]
        p=bytearray(T.splice(leaf,M-4,nd.end-(M-4),struct.pack('<I',len(q)+32)+bytes(hdr)+bytes(q)))
    p=bytearray(register(p,'main',LOG))
    out=core.pack(raw,p); assert core.hashes_match(out); open(dst,'wb').write(out)
    for l in LOG: print(' ',src.split('/')[-1],l)
if __name__=='__main__':
    for name in ('Auto','Chapter_Ism_3_3'):
        s='/home/claude/out143/save/000/'+name
        import os
        if not os.path.exists('/home/claude/save143/before_reg_'+name): shutil.copy(s,'/home/claude/save143/before_reg_'+name)
        run('/home/claude/save143/before_reg_'+name,s)
