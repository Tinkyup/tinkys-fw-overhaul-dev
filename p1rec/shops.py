import sys,struct;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell,key
def load(path):
    K=IsFile(open(path,'rb').read()); S=Schema(K)
    inst=[i for i in S.inst if i['name']=='店'][0]; t=S.types[inst['type']]; F=t['fields']
    shops=[]
    for r in range(inst['count']):
        o=inst['rows']+48*r; nm=key(K,o); cnt=struct.unpack_from('<H',K.data,o+0x12)[0]
        if (o+0x20) not in K.ptr: shops.append((nm,o,None,[])); continue
        tg=K.target(o+0x20)[1]
        shops.append((nm,o,tg,[(tg+112*i,[cell(K,tg+112*i,f) for f in F]) for i in range(cnt)]))
    return K,F,shops
