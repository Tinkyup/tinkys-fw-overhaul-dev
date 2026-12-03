import sys;sys.path.insert(0,'/home/claude/asf')
import asf2,dis as D
OPN=[o[0] for o in asf2.OPS]
def ann(m,op,a):
    if op in ('CALL','CALLSYS','CALLINTF','Thiscall1'): return D.fname(m,m['ufuncs'][a[0]])
    if op=='CALLBND': f,s=m['binds'][a[0]]; return 'bind:'+(f['name'].decode() if f else '?')
    t=asf2.OPS[OPN.index(op)][1]
    if 'QW' in t:
        q=a[0] if t in ('QW_ARG','QW_DW_ARG') else a[1]
        if q%2==0 and (q>>1)<len(m['ustrings']): return '"'+m['ustrings'][q>>1].decode('utf-8','replace')+'"'
        if q%2==1 and (q>>1)<len(m['ugprops']): return 'G:'+m['ugprops'][q>>1][0].decode()
    return ''
def dis(m,f,out=print,lo=0,hi=10**9):
    for k,i in enumerate(f['bc']):
        if lo<=k<hi:
            op=OPN[i[0]]; a=i[1:-1]; out(f'  {k:4} {op:10} {a} {ann(m,op,a)}')
if __name__=='__main__':
    m=asf2.load(sys.argv[1])
    for n,f in enumerate(m['funcs']):
        if f and sys.argv[2]==f['name'].decode('utf-8','replace'):
            lo=int(sys.argv[3]) if len(sys.argv)>3 else 0; hi=int(sys.argv[4]) if len(sys.argv)>4 else 10**9
            dis(m,f,lo=lo,hi=hi)
