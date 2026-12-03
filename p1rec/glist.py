import sys;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72')
from sk import SK
def load(path='/home/claude/gd/x/GameData/Growth.bin'):
    S=SK(path); K=S.K; pool=bytes(K.pool); D=bytes(K.data)
    st=lambda o: pool[o:pool.find(b'\0',o)].decode('utf-8','ignore')
    keys={s:st(v[1]) for s,v in K.ptr.items() if v[0]=='s' and st(v[1]).startswith('GLID_')}
    G={}
    for ks,name in keys.items():
        rs=ks-8; cat=D[rs+16]
        ent=[]
        for c in range(80):
            v=K.ptr.get(rs+40+8*c)
            if v and v[0]=='s': ent.append((c+1,st(v[1])))
        G.setdefault(name,{})[cat]=ent
    return G
