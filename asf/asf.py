"""AngelScript (2.3x) saved-bytecode reader/writer for Fortune's Weave ASF files.
Values are kept structurally; strings / datatypes / functions are re-deduplicated on write
exactly like asCWriter, so an unmodified module re-serialises byte-identically."""
import json,struct,os
OPS=json.load(open(os.path.join(os.path.dirname(__file__),'ops.json')))
FUNC_SYSTEM,FUNC_SCRIPT,FUNC_INTERFACE,FUNC_VIRTUAL,FUNC_FUNCDEF,FUNC_IMPORTED=0,1,2,3,4,5
ttIdentifier=None  # resolved lazily: token value used for identifier types
HDR=8208

class R:
    def __init__(s,b): s.b=b; s.p=0; s.strings=[]; s.dts=[]; s.funcs=[]
    def byte(s): v=s.b[s.p]; s.p+=1; return v
    def raw(s,n): v=s.b[s.p:s.p+n]; s.p+=n; return v
    def u64(s):
        b=s.byte(); neg=b&0x80; b&=0x7f
        if b&0x7f==0x7f: i=int.from_bytes(s.raw(8),'big')
        elif b&0x7e==0x7e: i=((b&1)<<48)|int.from_bytes(s.raw(6),'big')
        elif b&0x7c==0x7c: i=((b&3)<<40)|int.from_bytes(s.raw(5),'big')
        elif b&0x78==0x78: i=((b&7)<<32)|int.from_bytes(s.raw(4),'big')
        elif b&0x70==0x70: i=((b&0xf)<<24)|int.from_bytes(s.raw(3),'big')
        elif b&0x60==0x60: i=((b&0x1f)<<16)|int.from_bytes(s.raw(2),'big')
        elif b&0x40==0x40: i=((b&0x3f)<<8)|s.byte()
        else: i=b
        if neg: i=(-i)&0xFFFFFFFFFFFFFFFF
        return i
    def u32(s): return s.u64()&0xFFFFFFFF
    def s32(s):
        v=s.u32(); return v-(1<<32) if v&0x80000000 else v
    def u16(s): return s.u32()&0xFFFF
    def string(s):
        n=s.u32()
        if n&1: return s.strings[n//2]
        if n==0: return b''
        v=bytes(s.raw(n//2)); s.strings.append(v); return v
    def typeinfo(s):
        ch=chr(s.byte())
        if ch=='a':
            name=s.string(); ns=s.string(); n=s.u32(); subs=[]
            for _ in range(n):
                c=chr(s.byte())
                subs.append(('s',s.datatype()) if c=='s' else ('p',c,s.u32()))
            return ('a',name,ns,tuple(subs))
        if ch=='l': return ('l',s.typeinfo())
        if ch=='s': return ('s',s.string())
        if ch=='o': return ('o',s.string(),s.string())
        if ch=='c': return ('c',s.string(),s.typeinfo())
        assert ch=='\0',ch
        return None
    def datatype(s):
        idx=s.u32()
        if idx: return s.dts[idx-1]
        tok=s.u32(); slot=len(s.dts); s.dts.append(None)
        ti=s.typeinfo() if tok==IDENT else None
        bits=s.byte(); dt=(tok,ti,bits); s.dts[slot]=dt; return dt
    def sig(s):
        f={'name':s.string()}
        assert f['name']!=b'$dlgte'
        f['ret']=s.datatype(); n=s.u32(); f['params']=[s.datatype() for _ in range(n)]
        if n: k=s.u32(); f['inout']=[s.u32() for _ in range(k)]
        f['ftype']=s.u32(); ft=f['ftype']&~128
        if n: k=s.u32(); f['defargs']=[s.string() for _ in range(k)]
        f['obj']=s.typeinfo()
        if f['obj'] or f['name'][:4] in (b'get_',b'set_'): f['fl']=s.byte()
        if not f['obj']:
            if ft==FUNC_FUNCDEF:
                b=chr(s.byte()); f['fdns']=b
                f['ns']=s.string() if b=='n' else s.typeinfo()
            else: f['ns']=s.string()
        if f['ftype']&128: k=s.u32(); f['tsub']=[s.datatype() for _ in range(k)]
        return f
    def bytecode(s):
        n=s.u32(); ins=[]
        for _ in range(n):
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
            ins.append([op]+a)
        return ins
    def function(s,nodebug):
        c=chr(s.byte())
        if c=='\0': return None
        if c=='r': return s.funcs[s.u32()]
        assert c=='f',(c,hex(s.p))
        f={}; s.funcs.append(f); f.update(s.sig()); ft=f['ftype']&~128
        if ft==FUNC_SCRIPT:
            bits=f['bits']=s.byte()
            if not bits&4:
                f['bc']=s.bytecode(); f['vspace']=s.u32()
                if bits&8:
                    f['ovt']=[(s.typeinfo(),s.u32()) for _ in range(s.u32())]
                    if f['ovt']: f['onheap']=s.u32()
                    f['ovi']=[(s.u32(),s.s32(),s.u32()) for _ in range(s.u32())]
                if bits&16: f['tc']=[(s.u32(),s.u32()) for _ in range(s.u32())]
                if not nodebug:
                    f['lines']=[s.u32() for _ in range(s.u32())]
                    k=s.u32(); f['sect']=[(s.u32() if i%2==0 else s.string()) for i in range(k)]
                    f['vars']=[(s.u32(),s.s32(),s.string(),s.datatype()) for _ in range(s.u32())]
                if not nodebug:
                    f['secname']=s.string(); f['decl']=s.u32()
                    k=s.u64(); f['pnames']=[s.string() for _ in range(k)]
        elif ft in (FUNC_VIRTUAL,FUNC_INTERFACE): f['vft']=s.u32()
        elif ft==FUNC_FUNCDEF: f['fdbits']=s.byte()
        return f

class W:
    def __init__(s): s.o=bytearray(); s.smap={}; s.dts=[]; s.funcs=[]
    def byte(s,v): s.o.append(v)
    def u64(s,i):
        i&=0xFFFFFFFFFFFFFFFF
        neg= i>>63 and (i!= (i&0x7FFFFFFFFFFFFFFF))
        # AngelScript writes negatives as 0x80|magnitude
        if i&(1<<63): mag=(-i)&0xFFFFFFFFFFFFFFFF; flag=0x80
        else: mag=i; flag=0
        if mag<0x40: s.byte(flag|mag)
        elif mag<0x2000: s.byte(flag|0x40|(mag>>8)); s.byte(mag&0xff)
        elif mag<0x100000: s.byte(flag|0x60|(mag>>16)); s.o+= (mag&0xffff).to_bytes(2,'big')
        elif mag<0x8000000: s.byte(flag|0x70|(mag>>24)); s.o+=(mag&0xffffff).to_bytes(3,'big')
        elif mag<0x400000000: s.byte(flag|0x78|(mag>>32)); s.o+=(mag&0xffffffff).to_bytes(4,'big')
        elif mag<0x20000000000: s.byte(flag|0x7c|(mag>>40)); s.o+=(mag&0xffffffffff).to_bytes(5,'big')
        elif mag<0x1000000000000: s.byte(flag|0x7e|(mag>>48)); s.o+=(mag&0xffffffffffff).to_bytes(6,'big')
        else: s.byte(flag|0x7f); s.o+=mag.to_bytes(8,'big')
    def u32(s,v): s.u64(v if v>=0 else (v&0xFFFFFFFF)|(0xFFFFFFFF<<32))
    def s32(s,v): s.u32(v)
    def u16(s,v): s.u32(v if v<0x8000 or True else v)
    def string(s,v):
        if v in s.smap: s.u64(s.smap[v]*2+1); return
        s.u64(len(v)*2)
        if v: s.o+=v; s.smap[v]=len(s.smap)
    def typeinfo(s,t):
        if t is None: s.byte(0); return
        s.byte(ord(t[0]))
        if t[0]=='a':
            s.string(t[1]); s.string(t[2]); s.u32(len(t[3]))
            for sub in t[3]:
                if sub[0]=='s': s.byte(ord('s')); s.datatype(sub[1])
                else: s.byte(ord(sub[1])); s.u32(sub[2])
        elif t[0]=='l': s.typeinfo(t[1])
        elif t[0]=='s': s.string(t[1])
        elif t[0]=='o': s.string(t[1]); s.string(t[2])
        elif t[0]=='c': s.string(t[1]); s.typeinfo(t[2])
    def datatype(s,dt):
        for n,d in enumerate(s.dts):
            if d==dt: s.u64(n+1); return
        s.u64(0); s.dts.append(dt); s.u32(dt[0])
        if dt[0]==IDENT: s.typeinfo(dt[1])
        s.byte(dt[2])
    def sig(s,f):
        s.string(f['name']); s.datatype(f['ret']); s.u32(len(f['params']))
        for p in f['params']: s.datatype(p)
        if f['params']: s.u32(len(f['inout'])); [s.u32(x) for x in f['inout']]
        s.u32(f['ftype'])
        if f['params']: s.u32(len(f['defargs'])); [s.string(x) for x in f['defargs']]
        s.typeinfo(f['obj'])
        if 'fl' in f: s.byte(f['fl'])
        if not f['obj']:
            if 'fdns' in f:
                s.byte(ord(f['fdns'])); (s.string(f['ns']) if f['fdns']=='n' else s.typeinfo(f['ns']))
            else: s.string(f['ns'])
        if 'tsub' in f: s.u32(len(f['tsub'])); [s.datatype(x) for x in f['tsub']]
    def bytecode(s,ins):
        s.u32(len(ins))
        for i in ins:
            op=i[0]; t=OPS[op][1]; s.byte(op); a=i[1:]
            kinds={'NO_ARG':'','W_ARG':'w','wW_ARG':'w','rW_ARG':'w','rW_DW_ARG':'wd','wW_DW_ARG':'wd','W_DW_ARG':'wd',
                   'DW_ARG':'d','DW_DW_ARG':'dd','wW_rW_rW_ARG':'www','wW_rW_ARG':'ww','rW_rW_ARG':'ww','wW_W_ARG':'ww',
                   'wW_rW_DW_ARG':'wwd','rW_W_DW_ARG':'wwd','QW_ARG':'q','QW_DW_ARG':'qd','rW_QW_ARG':'wq','wW_QW_ARG':'wq',
                   'rW_DW_DW_ARG':'wdd'}[t]
            for k,v in zip(kinds,a):
                if k=='w': s.u32(v if v<0x8000 else v-0x10000)   # words are sign-extended when written
                elif k=='d': s.u32(v if v<0x80000000 else v-(1<<32))
                else: s.u64(v)
    def function(s,f,nodebug):
        if f is None: s.byte(0); return
        for n,g in enumerate(s.funcs):
            if g is f: s.byte(ord('r')); s.u64(n); return
        s.funcs.append(f); s.byte(ord('f')); s.sig(f); ft=f['ftype']&~128
        if ft==FUNC_SCRIPT:
            s.byte(f['bits'])
            if not f['bits']&4:
                s.bytecode(f['bc']); s.u32(f['vspace'])
                if f['bits']&8:
                    s.u32(len(f['ovt']))
                    for t,p in f['ovt']: s.typeinfo(t); s.u32(p)
                    if f['ovt']: s.u32(f['onheap'])
                    s.u32(len(f['ovi']))
                    for a,b,c in f['ovi']: s.u32(a); s.s32(b); s.u32(c)
                if f['bits']&16:
                    s.u32(len(f['tc']))
                    for a,b in f['tc']: s.u32(a); s.u32(b)
                if not nodebug:
                    s.u32(len(f['lines'])); [s.u32(x) for x in f['lines']]
                    s.u32(len(f['sect']))
                    for i,x in enumerate(f['sect']): (s.u32(x) if i%2==0 else s.string(x))
                    s.u32(len(f['vars']))
                    for a,b,c,d in f['vars']: s.u32(a); s.s32(b); s.string(c); s.datatype(d)
                if not nodebug:
                    s.string(f['secname']); s.u32(f['decl']); s.u64(len(f['pnames'])); [s.string(x) for x in f['pnames']]
        elif ft in (FUNC_VIRTUAL,FUNC_INTERFACE): s.u32(f['vft'])
        elif ft==FUNC_FUNCDEF: s.byte(f['fdbits'])

IDENT=5
def load(path):
    d=open(path,'rb').read()
    hdr=d[:HDR]; r=R(memoryview(d)[HDR:]); m={'hdr':hdr}
    m['nodebug']=r.u32()
    for k in ('enums','classes','funcdefs','typedefs','globals'):
        n=r.u32(); assert n==0,(path,k,n)
    m['funcs']=[r.function(m['nodebug']) for _ in range(r.u32())]
    m['gfuncs']=[r.function(m['nodebug']) for _ in range(r.u32())]
    m['binds']=[]
    for _ in range(r.u32()): m['binds'].append((r.function(m['nodebug']),r.string()))
    m['utypes']=[r.typeinfo() for _ in range(r.u32())]
    m['utypeids']=[r.datatype() for _ in range(r.u32())]
    m['ufuncs']=[]
    for _ in range(r.u32()):
        c=chr(r.byte()); m['ufuncs'].append(None if c=='n' else (c,r.sig()))
    m['ugprops']=[]
    for _ in range(r.u32()): m['ugprops'].append((r.string(),r.string(),r.datatype(),r.byte()))
    m['ustrings']=[r.string() for _ in range(r.u32())]
    m['uoprops']=[(r.typeinfo(),r.string()) for _ in range(r.u32())]
    m['tail']=bytes(r.b[r.p:])
    return m
def dump(m):
    w=W(); w.u32(m['nodebug'])
    for _ in range(5): w.u32(0)
    w.u32(len(m['funcs'])); [w.function(f,m['nodebug']) for f in m['funcs']]
    w.u32(len(m['gfuncs'])); [w.function(f,m['nodebug']) for f in m['gfuncs']]
    w.u32(len(m['binds']))
    for f,s in m['binds']: w.function(f,m['nodebug']); w.string(s)
    w.u32(len(m['utypes'])); [w.typeinfo(t) for t in m['utypes']]
    w.u32(len(m['utypeids'])); [w.datatype(t) for t in m['utypeids']]
    w.u32(len(m['ufuncs']))
    for u in m['ufuncs']:
        if u is None: w.byte(ord('n'))
        else: w.byte(ord(u[0])); w.sig(u[1])
    w.u32(len(m['ugprops']))
    for a,b,c,d in m['ugprops']: w.string(a); w.string(b); w.datatype(c); w.byte(d)
    w.u32(len(m['ustrings'])); [w.string(x) for x in m['ustrings']]
    w.u32(len(m['uoprops']))
    for t,n in m['uoprops']: w.typeinfo(t); w.string(n)
    body=bytes(w.o)+m['tail']
    hdr=bytearray(m['hdr']); struct.pack_into('<I',hdr,8,len(body))
    return bytes(hdr)+body
