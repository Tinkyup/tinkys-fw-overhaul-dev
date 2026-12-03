import sys, difflib, hashlib, pickle
sys.path.insert(0,'/home/claude')
from isfile import IsFile
from isschema import Schema
def canon_rows(sc, inst):
    out=[]
    for off,lab in sc.rows(inst):
        c=sc.row_canon(inst,off)
        out.append((lab, c))
    return out
def h(c): return hashlib.sha1(pickle.dumps(sorted(c.items()))).hexdigest()
def diff(fa, fb, show=4):
    A=Schema(IsFile(open(fa,'rb').read())); B=Schema(IsFile(open(fb,'rb').read()))
    res={}
    for ia,ib in zip(A.inst,B.inst):
        assert ia['name']==ib['name']
        ra=canon_rows(A,ia); rb=canon_rows(B,ib)
        ka=[h(c) for l,c in ra]; kb=[h(c) for l,c in rb]
        ops=[o for o in difflib.SequenceMatcher(None,ka,kb,autojunk=False).get_opcodes() if o[0]!='equal']
        res[ia['name']]=(ra,rb,ops)
        print('  sheet',ia['name'],'A',len(ra),'B',len(rb),'non-equal blocks',len(ops))
        for op,i1,i2,j1,j2 in ops[:show]:
            print('    ',op,'A[%d:%d]'%(i1,i2),[ra[i][0] for i in range(i1,min(i2,i1+3))],'B[%d:%d]'%(j1,j2),[rb[j][0] for j in range(j1,min(j2,j1+3))])
    return A,B,res
if __name__=='__main__':
    for fn in sys.argv[3:]:
        print('==',fn); diff(sys.argv[1]+fn, sys.argv[2]+fn)
