import sys,struct;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
RS=216
class TL:
    def __init__(s,path):
        s.F=IsFile(open(path,'rb').read()); s.S=Schema(s.F); s.t=s.S.types[s.S.inst[0]['type']]
        s.off={f[0]:f[3] for f in s.t['fields']}
    def grp(s,name):
        F=s.F; lo=F.find_label(name); assert lo is not None,name
        return lo,struct.unpack_from('<H',F.data,lo+0x12)[0],F.target(lo+0x20)[1]
    def strs_at(s,o):
        F=s.F; c=struct.unpack_from('<H',F.data,o)[0]
        if not c: return []
        arr=F.target(o+8)[1]; return [F.target(arr+8*i)[1] for i in range(c)]
    def rows(s,name):
        lo,c,b=s.grp(name); return [b+RS*k for k in range(c)]
    def args(s,o): return s.strs_at(o+s.off['引数'])
    def set_args(s,o,items):
        F=s.F; a=o+s.off['引数']; F.ptr.pop(a+8,None)
        arr=F.append(bytes(8*len(items)))
        for q,x in enumerate(items): F.set_ptr(arr+8*q,('s',x))
        struct.pack_into('<HH',F.data,a,len(items),8); F.set_ptr(a+8,('d',arr))
    def maxid(s):
        F=s.F; m=0
        for lo,n in F.labels: m=max(m,struct.unpack_from('<H',F.data,lo+0x16)[0])
        for nm in [F.pstr(n) if not isinstance(n,str) else n for _,n in F.labels]:
            try: lo,c,b=s.grp(nm)
            except Exception: continue
            if b+RS*c>len(F.data): continue
            for k in range(c): m=max(m,struct.unpack_from('<H',F.data,b+RS*k+0x16)[0])
        return m
    def append_row(s,name,tmpl):
        F=s.F; tb=bytes(F.data[tmpl:tmpl+RS]); tp={x-tmpl:F.ptr[x] for x in F.ptr if tmpl<=x<tmpl+RS}
        nid=s.maxid()+1
        lo,c,b=s.grp(name); end=b+RS*c
        F.insert(end,RS); lo,c,b=s.grp(name)
        F.data[end:end+RS]=tb
        for rel,v in tp.items(): F.ptr[end+rel]=v
        struct.pack_into('<H',F.data,end+0x10,c); struct.pack_into('<H',F.data,end+0x16,nid)
        struct.pack_into('<H',F.data,lo+0x12,c+1)
        return end
    def delete_row(s,name,at):
        F=s.F
        for sl in [x for x in F.ptr if at<=x<at+RS]: F.ptr.pop(sl)
        F.slot_order=[x for x in F.slot_order if not at<=x<at+RS]
        del F.data[at:at+RS]
        mv=lambda x: x-RS if x>=at+RS else x
        F.ptr={mv(t):(k,mv(v) if k=='d' else v) for t,(k,v) in F.ptr.items()}
        F.slot_order=[mv(t) for t in F.slot_order]
        for l in F.labels: l[0]=mv(l[0])
        lo,c,b=s.grp(name); struct.pack_into('<H',F.data,lo+0x12,c-1)
        for k in range(c-1): struct.pack_into('<H',F.data,b+RS*k+0x10,k)
    def save(s,path): open(path,'wb').write(s.F.encode())
