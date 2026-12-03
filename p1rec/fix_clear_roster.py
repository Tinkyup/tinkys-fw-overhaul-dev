import sys,struct,json; sys.path.insert(0,'/home/claude/save143'); sys.path.insert(0,'/home/claude/sync193')
from rl import *
import sync as SY
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
MAR=core.id_hash('PID_マーナ'); nm=lambda pid: 'Maria' if pid==MAR else U.get('%08x'%pid,{}).get('name','?')
NUZ=core.id_hash('PID_ヌッツォ'); POT=core.id_hash('IID_調合薬'); FR=core.id_hash('IID_邪剣フラガラッハ')
def cap_nuzzuo(p,LOG):
    f=core.SaveFile(p); hb=struct.pack('<I',NUZ); i=0; recs=[]
    while True:
        i=p.find(hb,i)
        if i<0: break
        try:
            u=core.SaveUnit.read(f,i-10)
            if u.person==NUZ and 500<u.end-u.start<5000: recs.append(u.start)
        except Exception: pass
        i+=1
    for st in sorted(recs,reverse=True):
        f=core.SaveFile(p); u=core.SaveUnit.read(f,st); items=core.unit_items(f,u)
        nrm=[x for x in items if not x.magic]; mg=[x for x in items if x.magic]
        if len(nrm)<=6: continue
        drop=next((k for k,x in enumerate(nrm) if x.id==POT),None)
        if drop is None: drop=next(k for k,x in enumerate(nrm) if x.id!=FR)
        del nrm[drop]
        p=bytearray(core.with_items(f,u,nrm+mg)); LOG.append(('Nuzzuo',hex(st),'7 -> 6 items'))
    return p
def clean(q,v):
    t=core.tail_at(q,v.start,v.end); q[t-9]=0
    f=core.SaveFile(q); g=core.gear(f,v)
    if g and g.legion: q[t-10-15]=0
    s=squad_at(q,v.start,v.end)
    if s is None:
        e=v.end
        while q[e-1]==0 and q[e-3:e-1]!=b'\xff\xff': e-=1
        assert q[e-7:e]==b'\x00\x00\x00\x00\x00\xff\xff',(nm(v.person),q[v.end-12:v.end].hex())
        return
    q[s:s+7]=b'\x00\x00\x00\x00\x00\xff\xff'
def squad_at(q,st,end):
    for j in range(end-11,st,-1):
        if q[j]==4 and q[j+1]==0 and q[j+2]==5 and q[j+3]<=16:
            s=j+4+8*q[j+3]
            if 7<=end-s<=10 and not any(q[s+7:end]): return s
    return None
def rebuild(q,LOG,SRC,order):
    r=route_lists(q)
    if r is None: LOG.append(('no roster',)); return q
    # replace existing entries
    k=0
    while True:
        f,T,i,ks,L=route_lists(q); ro=L[2]
        if k>=len(ro): break
        u=ro[k]; k+=1
        if u.person not in SRC: LOG.append(('not in army - kept',nm(u.person))); continue
        sT,node=SRC[u.person]; blob=sT.copy_object(node,u.start)
        q=bytearray(T.splice(ks[2],u.start,u.end-u.start,blob))
    # append missing
    for pid in order:
        f,T,i,ks,L=route_lists(q); N=T.nodes; ro=L[2]
        if pid in {u.person for u in ro}: continue
        sT,node=SRC[pid]; at=ro[-1].end; cnt_at=N[ks[2]].start+5
        assert q[cnt_at]==len(ro) and q[N[ks[2]].start+4]==0x10 and q[cnt_at+1]==0
        q=bytearray(T.splice(ks[2],at,0,sT.copy_object(node,at))); q[cnt_at]=len(ro)+1
    f,T,i,ks,L=route_lists(q)
    for v in L[2]: clean(q,v)
    f,T,i,ks,L=route_lists(q)
    LOG.append(('roster',len(L[2]),'count byte',q[T.nodes[ks[2]].start+5],'levels',sorted({q[v.start+59] for v in L[2]})))
    return q
def run(fn,src_army):
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read(); p=bytearray(core.unpack(raw)); LOG=[]
    p=cap_nuzzuo(p,LOG)
    if src_army:
        SRC,order=src_army; p=rebuild(p,LOG,SRC,order)
    core.SaveTree.read(p); core.SaveFile(p).units()
    out=core.pack(raw,p); open(path,'wb').write(out)
    print(fn,LOG,flush=True)
if __name__=='__main__':
    import os
    ROSTER={'Auto','Chapter_Ism_3_1','Chapter_Ism_3_2','Chapter_Ism_3_3','Route_Ism','Part_Ism_3'}
    p=bytearray(core.unpack(open('/home/claude/out175/000/Auto','rb').read())); f=core.SaveFile(p); T=core.SaveTree.read(p)
    SRC={}
    for u in pool_units(f,T): SRC.setdefault(u.person,(T,T.node_at(u.start)))
    order=[u.person for u in pool_units(f,T)]; order=list(dict.fromkeys(order))
    assert all(x in SRC for x in order),[nm(x) for x in order if x not in SRC]
    for fn in sorted(os.listdir('/home/claude/out175/000')):
        if fn=='Global' or fn.endswith('.bak'): continue
        try: run(fn,(SRC,order) if fn in ROSTER else None)
        except core.SaveError as e: print(fn,'skip',e)
