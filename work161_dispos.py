import sys,struct,os
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
def groups(path):
    F=IsFile(open(path,'rb').read()); S=Schema(F)
    t=S.types[S.inst[0]['type']]; rs=t['rs']; names=[f[0] for f in t['fields']]
    out=[]
    for lo,n in F.labels:
        nm=F.pstr(n) if not isinstance(n,str) else n
        try:
            c=struct.unpack_from('<H',F.data,lo+0x12)[0]; slot=F.target(lo+0x20)
        except Exception: continue
        if not slot or slot[0]!='d': continue
        b=slot[1]; rows=[]
        for k in range(c):
            o=b+rs*k
            try: rows.append(dict(zip(names,[cell(F,o,f) for f in t['fields']])))
            except Exception as e: rows.append({'err':str(e)})
        # group condition text in header?
        out.append((nm,lo,rows))
    return F,S,out
if __name__=='__main__':
    F,S,G=groups(sys.argv[1])
    print([ (i['name'],i['count']) for i in S.inst])
    for nm,lo,rows in G:
        print('==',nm,len(rows), 'hdr',F.data[lo:lo+0x30].hex())
        for r in rows:
            if r.get('軍')!=1: print('   ',r.get('個人'),'軍',r.get('軍'),'N',r.get('ノーマル'),'Lv',r.get('レベル'),'cond',r.get('条件'),r.get('条件引数'),'AI',r.get('AIフラグ'))
