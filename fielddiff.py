import sys; sys.path.insert(0,'/home/claude')
from sheetdiff import diff
def short(v,n=140):
    s=repr(v); return s if len(s)<=n else s[:n]+'…'
fa,fb=sys.argv[1],sys.argv[2]
A,B,res=diff(fa,fb,show=0)
for sheet,(ra,rb,ops) in res.items():
    for op,i1,i2,j1,j2 in ops:
        if op!='replace':
            print('[%s] %s A%s B%s'%(sheet,op,[ra[i][0] for i in range(i1,i2)][:8],[rb[j][0] for j in range(j1,j2)][:8])); continue
        if i2-i1!=j2-j1: print('[%s] uneven replace'%sheet,i1,i2,j1,j2)
        for i,j in zip(range(i1,i2),range(j1,j2)):
            la,ca=ra[i]; lb,cb=rb[j]
            fs=[k for k in ca if ca[k]!=cb.get(k)]
            print('[%s] row A#%d B#%d %s'%(sheet,i,j,la or lb))
            for k in fs: print('      %-12s A=%s\n      %-12s B=%s'%(k,short(ca[k]),'',short(cb[k])))
