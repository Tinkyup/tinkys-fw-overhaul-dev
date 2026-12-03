import sys,struct,os
exec(open('/tmp/lh.py').read())
def entries(f,at):
    p=f.payload; end=f.ptr(at); n=struct.unpack_from('<H',p,at+5)[0]; i=at+7; k=0; out=[]
    while k<n and i<end:
        if p[i]==0: i+=1; k+=1; continue
        out.append(i); i+=17; k+=1
    return out
for fn in sorted(os.listdir('/home/claude/out175/000')):
    if fn.endswith('.bak') or 'Copy' in fn or fn=='Global': continue
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read(); q=bytearray(core.unpack(raw)); f=core.SaveFile(q); T=core.SaveTree.read(q)
    ps=core.party_store(f)
    if not ps: continue
    held=set()
    for u in pool_units(f,T):
        a=legslot(q,u)
        if a is not None: held.add((q[a+1],q[a+2]))
    seen=set(); ch=[]
    for o in entries(f,ps[2]):
        k=(q[o+1],q[o+2])
        if not k[1]: continue
        if k not in held or k in seen: q[o+2]=0; ch.append(k)
        seen.add(k)
    if ch:
        core.SaveTree.read(q); out=core.pack(raw,q); open(path,'wb').write(out); print(fn,'freed',ch,core.hashes_match(out))
