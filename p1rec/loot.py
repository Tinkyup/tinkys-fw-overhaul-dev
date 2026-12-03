import sys,struct;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell,key
def load(K):
    S=Schema(K); inst=[i for i in S.inst if i['name']=='抽選'][0]; t=S.types[inst['type']]; F=t['fields']
    out=[]
    for r in range(inst['count']):
        a=inst['rows']+48*r; cnt=struct.unpack_from('<H',K.data,a+0x12)[0]
        tg=K.target(a+0x20)[1] if (a+0x20) in K.ptr else None
        out.append((key(K,a),a,tg,[(tg+72*i,[cell(K,tg+72*i,f) for f in F]) for i in range(cnt)] if tg else []))
    return inst,t,out
