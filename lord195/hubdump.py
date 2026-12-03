import sys,struct
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
def load(path):
    F=IsFile(open(path,'rb').read()); S=Schema(F); t=S.types[S.inst[0]['type']]
    return F,t
def group_rows(F,t,name):
    lo=F.find_label(name); c=struct.unpack_from('<H',F.data,lo+0x12)[0]; b=F.target(lo+0x20)[1]
    out=[]
    for k in range(c):
        o=b+t['rs']*k; vals=[cell(F,o,f) for f in t['fields']]
        sc=[(vals[i],vals[i+1]) for i in range(8,20,2) if vals[i]]
        out.append(dict(pid=vals[0],label=vals[1],pos=tuple(round(x,1) for x in struct.unpack_from('<4f',F.data,o+80)),scripts=sc,o=o))
    return out
def all_groups(F):
    res=[]
    for lo,n in F.labels:
        nm=F.pstr(n) if not isinstance(n,str) else n
        try:
            slot=F.target(lo+0x20)
            if slot and slot[0]=='d': res.append(nm)
        except Exception: pass
    return res
if __name__=='__main__':
    F,t=load(sys.argv[1])
    for g in sys.argv[2:]:
        print('==',g)
        for r in group_rows(F,t,g): print('  ',r['pid'],r['label'],r['pos'],r['scripts'])
