import sys,struct,random;sys.path.insert(0,'/home/claude/lord195');sys.path.insert(0,'/home/claude/repo/fefw-editor')
from bat2 import real_records,slot,NAME
import fefw_core as core
random.seed(2026)
def entries(f,at):
    p=f.payload; end=f.ptr(at); n=struct.unpack_from('<H',p,at+5)[0]; i=at+7; k=0; out=[]
    while k<n and i<end:
        if p[i]==0: i+=1; k+=1; continue
        out.append(i); i+=17; k+=1
    return out
def run(fn):
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    try: f=core.SaveFile(core.unpack(raw))
    except Exception as e: print(fn,'skip',e); return
    ps,rs=core.party_store(f),core.reliquary_store(f)
    if not ps or not rs: print(fn,'no stores'); return
    R=core.legions(f,rs[2]); rid={l.id for l in R}; byrow={}
    for l in R: byrow.setdefault(l.row,l.id)
    # rows in use by the party pool or by unit records with ids the catalog doesn't know
    need=set(); p=f.payload
    for o in entries(f,ps[2]):
        if struct.unpack_from('<Q',p,o+9)[0] not in rid: need.add(p[o+1])
    for blk in ('UnitPool','GameUserData'):
        for u in real_records(f,blk):
            a=slot(p,u)
            if a is not None and p[a]==1 and struct.unpack_from('<Q',p,a+9)[0] not in rid: need.add(p[a+1])
    added=[]
    for row in sorted(need):
        if row not in byrow:
            nid=random.getrandbits(63)|(1<<62); R.append(core.Legion(row,0,nid)); byrow[row]=nid; added.append(row)
    if added: f=core.SaveFile(core.with_legions(f,core.reliquary_store(f)[2],R))
    p=f.payload; rid={l.id for l in core.legions(f,core.reliquary_store(f)[2])}
    fixed=0
    for o in entries(f,core.party_store(f)[2]):
        if struct.unpack_from('<Q',p,o+9)[0] not in rid: struct.pack_into('<Q',p,o+9,byrow[p[o+1]]); fixed+=1
    recs=0
    for blk in ('UnitPool','GameUserData'):
        for u in real_records(f,blk):
            a=slot(p,u)
            if a is not None and p[a]==1 and struct.unpack_from('<Q',p,a+9)[0] not in rid:
                struct.pack_into('<Q',p,a+9,byrow[p[a+1]]); recs+=1
    core.SaveTree.read(p); core.SaveFile(p).units()
    out=core.pack(raw,p); open(path,'wb').write(out)
    print(fn,'catalog +',added,'| pool entries fixed',fixed,'| unit records fixed',recs,'| hash',core.hashes_match(out),flush=True)
for fn in sys.argv[1:]: run(fn)
