"""Overwrite the Part 2 clear-roster copies in a save with the matching units from another save (inventory, skills, stats).
usage: sync.py TARGET SOURCE OUT"""
import sys,struct,json; sys.path.insert(0,'/home/claude/save143')
from rl import *
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
nm=lambda pid: U.get('%08x'%pid,{}).get('name','?') if pid!=core.id_hash('PID_マーナ') else 'Maria'
def source_units(path):
    raw=open(path,'rb').read(); p=bytearray(core.unpack(raw)); f=core.SaveFile(p); T=core.SaveTree.read(p)
    pool=f.block('UnitPool'); out={}
    first={u.start for u in f.units()}   # units out with the active squad carry an extra map-state block; skip them
    for s in [x for x in T._u_starts if x not in first]:
        if pool.start<=s<pool.end:
            u=core.SaveUnit.read(f,s); out.setdefault(u.person,(T,T.node_at(s)))
    return out
def fix(q,label,LOG,SRC):
    q=bytearray(q); r=route_lists(q)
    if r is None: LOG.append((label,'no clear roster')); return bytes(q)
    f,T,i,ks,L=r
    for li in range(len(L)):
        k=0
        while True:
            f,T,i,ks,L=route_lists(q); ro=L[li]
            if k>=len(ro): break
            u=ro[k]; k+=1
            if u.person not in SRC: LOG.append((label,li,nm(u.person),'not in source - kept')); continue
            sT,node=SRC[u.person]
            blob=sT.copy_object(node,u.start)
            q=bytearray(T.splice(ks[li],u.start,u.end-u.start,blob))
            f2,T2,i2,ks2,L2=route_lists(q); v=L2[li][k-1]; assert v.person==u.person
            t=core.tail_at(q,v.start,v.end); q[t-9]=0
            g=core.gear(core.SaveFile(q),v)
            if g and g.legion: q[t-10-15]=0
        LOG.append((label,'roster',li,'synced',len(L[li])))
    return bytes(q)
def run(dst_path,src_path,out):
    SRC=source_units(src_path)
    raw=open(dst_path,'rb').read(); assert core.hashes_match(raw); p=bytearray(core.unpack(raw)); LOG=[]
    for M in sorted(embeds(p),reverse=True):
        size=struct.unpack_from('<I',p,M+4)[0]
        q=bytearray(fix(p[M+32:M+32+size],'snapshot@%d'%M,LOG,SRC))
        while len(q)&3: q.append(0)
        hdr=bytearray(p[M:M+32]); struct.pack_into('<I',hdr,4,len(q))
        T=core.SaveTree.read(p); leaf=T.node_at(M-8); nd=T.nodes[leaf]
        p=bytearray(T.splice(leaf,M-4,nd.end-(M-4),struct.pack('<I',len(q)+32)+bytes(hdr)+bytes(q)))
    p=bytearray(fix(p,'main',LOG,SRC))
    o=core.pack(raw,p); assert core.hashes_match(o); open(out,'wb').write(o)
    for l in LOG: print(' ',l)
if __name__=='__main__': run(*sys.argv[1:4])
