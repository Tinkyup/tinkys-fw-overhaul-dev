import sys,struct;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
def dump(path):
    F=IsFile(open(path,'rb').read()); S=Schema(F); out={}
    types={}
    for i in S.inst: types[i['name']]=S.types[i['type']]
    pref={'キャラ':'配置','イベント':'イベント範囲','ロケータ':'ロケータ','オブジェクト':'オブジェクト'}
    for lo,n in F.labels:
        t=next((types[v] for k,v in pref.items() if n.startswith(k)),None)
        if t is None: continue
        try: c=struct.unpack_from('<H',F.data,lo+0x12)[0]; tg=F.target(lo+0x20)
        except Exception: continue
        if not(tg and tg[0]=='d'): continue
        rows=[]
        for k in range(c):
            o=tg[1]+t['rs']*k
            try: rows.append(tuple(str(cell(F,o,f)) for f in t['fields']))
            except Exception as e: rows.append(('ERR',))
        out[n]=rows
    return out
A=dump(sys.argv[1]); B=dump(sys.argv[2])
print('groups',len(A),len(B))
for g in A:
    if A[g]!=B.get(g):
        ra,rb=A[g],B.get(g,[])
        print('CHANGED',g,len(ra),'->',len(rb),' removed',len([r for r in ra if r not in rb]),' added',len([r for r in rb if r not in ra]))
