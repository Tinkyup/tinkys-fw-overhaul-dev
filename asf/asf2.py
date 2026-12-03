"""Read-only full-module ASF reader (enums, classes, globals) with instruction byte positions,
for in-place patching of battle-map scripts. Built on asf.R."""
import sys,struct
sys.path.insert(0,'/home/claude/asf')
import asf
from asf import R,OPS,HDR,FUNC_SCRIPT,FUNC_VIRTUAL,FUNC_INTERFACE,FUNC_FUNCDEF
OBJ_ENUM=1<<26; OBJ_TYPEDEF=1<<28; OBJ_SHARED=1<<22  # asOBJ_* (2.38 values)
class R2(R):
    def bytecode(s):
        n=s.u32(); ins=[]
        for _ in range(n):
            start=s.p
            op=s.byte(); t=OPS[op][1]; a=[]
            if t=='NO_ARG': pass
            elif t in ('W_ARG','wW_ARG','rW_ARG'): a=[s.u16()]
            elif t in ('rW_DW_ARG','wW_DW_ARG','W_DW_ARG'): a=[s.u16(),s.u32()]
            elif t=='DW_ARG': a=[s.u32()]
            elif t=='DW_DW_ARG': a=[s.u32(),s.u32()]
            elif t=='wW_rW_rW_ARG': a=[s.u16(),s.u16(),s.u16()]
            elif t in ('wW_rW_ARG','rW_rW_ARG','wW_W_ARG'): a=[s.u16(),s.u16()]
            elif t in ('wW_rW_DW_ARG','rW_W_DW_ARG'): a=[s.u16(),s.u16(),s.u32()]
            elif t=='QW_ARG': a=[s.u64()]
            elif t=='QW_DW_ARG': a=[s.u64(),s.u32()]
            elif t in ('rW_QW_ARG','wW_QW_ARG'): a=[s.u16(),s.u64()]
            elif t=='rW_DW_DW_ARG': a=[s.u16(),s.u32(),s.u32()]
            else: raise ValueError('op %d %s at %x'%(op,t,s.p))
            ins.append([op]+a+[('@',start+HDR,s.p+HDR)])
        return ins
    def typedecl1(s):
        name=s.string(); flags=int.from_bytes(s.raw(4),'big'); size=s.u32(); ns=s.string()
        t={'name':name,'flags':flags,'size':size,'ns':ns}
        if flags&OBJ_SHARED: t['ext']=chr(s.byte())
        return t
    def typedecl2(s,t,nd):
        if t['flags']&OBJ_ENUM:
            t['values']=[(s.string(),struct.unpack('<i',bytes(s.raw(4)))[0]) for _ in range(s.u32())]
        elif t['flags']&OBJ_TYPEDEF: t['alias']=s.u32()
        else:
            t['derived']=s.typeinfo()
            n=s.u32(); t['intf']=[]
            iface=bool(t['flags']&(1<<15)) and False
            for _ in range(n):
                ti=s.typeinfo(); t['intf'].append((ti,s.u32()))
            t['destruct']=s.function(nd)
            t['ctors']=[]
            for _ in range(s.u32()): t['ctors'].append((s.function(nd),s.function(nd)))
            t['methods']=[s.function(nd) for _ in range(s.u32())]
            t['vft']=[s.function(nd) for _ in range(s.u32())]
    def typedecl3(s,t):
        t['props']=[(s.string(),s.datatype(),s.u32()) for _ in range(s.u32())]

def load(path):
    d=open(path,'rb').read(); r=R2(memoryview(d)[HDR:]); m={'raw':d}
    nd=m['nodebug']=r.u32()
    m['enums']=[]
    for _ in range(r.u32()):
        t=r.typedecl1(); r.typedecl2(t,nd); m['enums'].append(t)
    m['classes']=[r.typedecl1() for _ in range(r.u32())]
    m['funcdefs']=[r.function(nd) for _ in range(r.u32())]
    for t in m['classes']: r.typedecl2(t,nd)
    for t in m['classes']: r.typedecl3(t)
    m['typedefs']=[]
    for _ in range(r.u32()):
        t=r.typedecl1(); r.typedecl2(t,nd); m['typedefs'].append(t)
    m['globals']=[]
    for _ in range(r.u32()):
        m['globals'].append((r.string(),r.string(),r.datatype(),r.function(nd)))
    m['funcs']=[r.function(nd) for _ in range(r.u32())]
    m['gfuncs']=[r.function(nd) for _ in range(r.u32())]
    m['binds']=[(r.function(nd),r.string()) for _ in range(r.u32())]
    m['utypes']=[r.typeinfo() for _ in range(r.u32())]
    m['utypeids']=[r.datatype() for _ in range(r.u32())]
    m['ufuncs']=[]
    for _ in range(r.u32()):
        c=chr(r.byte()); m['ufuncs'].append(None if c=='n' else (c,r.sig()))
    m['ugprops']=[(r.string(),r.string(),r.datatype(),r.byte()) for _ in range(r.u32())]
    m['ustrings']=[r.string() for _ in range(r.u32())]
    m['uoprops']=[(r.typeinfo(),r.string()) for _ in range(r.u32())]
    m['tail']=bytes(r.b[r.p:]); m['allfuncs']=r.funcs
    return m
