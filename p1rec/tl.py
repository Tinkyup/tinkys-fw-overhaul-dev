import sys,struct;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72');sys.path.insert(0,'/home/claude/gd')
from sk import SK
from dump import cell
RS=216
def load(path):
    S=SK(path); return S
def sections(S):
    K=S.K; out=[]
    for lo,n in K.labels:
        nm=K.pstr(n) if not isinstance(n,str) else n
        try: tg=K.target(lo+0x20)
        except Exception: continue
        if not tg or tg[0]!='d': continue
        cnt=struct.unpack_from('<H',K.data,lo+0x12)[0]; out.append((nm,lo,cnt,tg[1]))
    return out
def rows(S,b,cnt):
    t=S.S.types[S.S.inst[0]['type']]; K=S.K
    def c(a,f):
        try: return cell(K,a,f)
        except Exception: return '?'
    return [(b+RS*k,{f[0]:c(b+RS*k,f) for f in t['fields']}) for k in range(cnt)]
