import sys;sys.path.insert(0,'/home/claude/asf')
import asf
OPN=[o[0] for o in asf.OPS]
def fname(m,u):
    if u is None: return 'None'
    c,f=u; ns=f.get('ns',b'') if isinstance(f.get('ns'),bytes) else b''
    obj=f['obj'][1].decode() if f['obj'] and f['obj'][0] in 'o' else ('' if not f['obj'] else str(f['obj'][1]))
    return (obj+'::' if obj else (ns.decode()+'::' if ns else ''))+f['name'].decode('utf-8','replace')
def dis(m,f,out=print):
    for k,i in enumerate(f['bc']):
        op=OPN[i[0]]; a=i[1:]; note=''
        if op in ('CALL','CALLSYS','CALLINTF','Thiscall1') : note=fname(m,m['ufuncs'][a[0]])
        if op=='CALLBND': note='bind:'+m['binds'][a[0]][0]['name'].decode() if a[0]<len(m['binds']) else '?'
        if op in ('PGA','PshGPtr') and a[0]%2==0: note='"'+m['ustrings'][a[0]>>1].decode('utf-8','replace')+'"'
        out(f'  {k:4} {op:10} {a} {note}')
if __name__=='__main__':
    m=asf.load(sys.argv[1])
    for n,f in enumerate(m['funcs']):
        print(f'== F{n} {f["name"].decode()} params={len(f["params"])} ninstr={len(f["bc"])}')
        if len(sys.argv)>2 and sys.argv[2] in f['name'].decode(): dis(m,f)
