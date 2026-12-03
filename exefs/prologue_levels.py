"""Code patch: Hong Hua (serial 40) and Troy (serial 41) join at Lv 40 / 45 while the game state says Part 0 (prologue).
Every read of Person.固定成長 (`ldrb wT,[xP,#0x1ba]`) goes through a stub."""
import sys,struct,re,json,numpy as np
sys.path.insert(0,'.')
from build_varpatches import used,write,R
from ctx import fstart
exec(open('charge_nocam.py').read().split("HOOK=")[0])
w=np.frombuffer(mem[:len(mem)//4*4],dtype='<u4')
sites=[int(i)*4 for i in np.nonzero((w&0xfffffc00)==(0x39400000|(0x1ba<<10)))[0] if 0x600000<int(i)*4<0x1a50000]
PAC=0xd503237f
info=[]
for s in sites:
    v=int(w[s//4]); T=v&31; P=(v>>5)&31
    f=fstart(s)
    head=list(md.disasm(mem[f:f+4*12],f))
    assert head[0].mnemonic=='pacibsp' and any('x30' in x.op_str and x.mnemonic=='stp' for x in head),hex(s)
    near=list(md.disasm(mem[s-4*40:s+4*40],s-4*40))
    assert not any(re.search(r'\b[wx]1[67]\b',x.op_str) for x in near),hex(s)
    # not after the frame is torn down: no retab between function start and site without crossing? (sites are mid-function)
    assert T not in (16,17,30) and P not in (16,17,30)
    info.append((s,T,P))
print(len(info),'sites',sorted({(T,P) for s,T,P in info}))
U=used()
G=[a for a,l in json.load(open('gaps_free.json')) if l>=7 and 0x600000<a<0xa00000 and not any((a+k) in U for k in range(28))]
G=[a for a in G if next(md.disasm(mem[a-4:a],a-4)).mnemonic in ('ret','retab','b','br')]
gi=[0]
code={}
def place(items):
    """items: list of ('L',name) labels or instruction templates (str with {label} refs). Returns label->addr; fills code."""
    ins=[x for x in items if not isinstance(x,tuple)]
    # pass 1: addresses
    addr=[]; labels={}; g=None; k=6; pend=[]
    seq=[]
    for it in items:
        if isinstance(it,tuple): pend.append(it[1]); continue
        if k==6:
            ng=G[gi[0]]; gi[0]+=1
            if g is not None: seq.append((g+24,'b #%d'%ng))
            g=ng; k=0
        a=g+4*k; k+=1
        for p in pend: labels[p]=a
        pend=[]; seq.append((a,it))
    assert not pend
    return labels,seq
def emit(labels,seq,allL):
    for a,t in seq:
        t=re.sub(r'\{(\w+)\}',lambda m:'#%d'%allL[m.group(1)],t)
        m=re.match(r'(bl?) #(\d+)$',t)
        code[a]=b(a,int(m.group(2)),m.group(1)=='bl') if m else asm_at(t,a)
def asm_at(t,a):
    m=re.match(r'adrp x(\d+),(0x[0-9a-f]+)$',t)
    if m: return adrp(a,int(m.group(2),16),int(m.group(1)))
    m=re.match(r'(cbz|cbnz) ([wx])(\d+),#(\d+)$',t)
    if m:
        v=cbz(a,int(m.group(4)),int(m.group(3)),m.group(2)=='x'); assert abs(int(m.group(4))-a)<0xff000
        return v|(0x01000000 if m.group(1)=='cbnz' else 0)
    return asm(t)
allL={}; allseq=[]
for T in sorted({T for s,T,P in info}):
    items=[('L','core%d'%T),
      'ldrb w%d,[x17,#0x1ba]'%T,
      'adrp x16,0x220a000','ldr x16,[x16,#0xb10]','cbz x16,{ret%d}'%T,
      'ldr w16,[x16,#0x3c]','cbz w16,{pok%d}'%T,'sub w16,w16,#1','cbnz w16,{ret%d}'%T,
      ('L','pok%d'%T),
      'adrp x16,0x220a000','ldr x16,[x16,#0xb10]','ldrb w16,[x16,#0xf]','cbz w16,{rok%d}'%T,'sub w16,w16,#9','cbnz w16,{ret%d}'%T,
      ('L','rok%d'%T),
      'ldrb w16,[x17,#0x30]','sub w16,w16,#40','cbz w16,{l40_%d}'%T,
      'sub w16,w16,#1','cbnz w16,{ret%d}'%T,
      'mov w%d,#45'%T,
      ('L','ret%d'%T),'ret',
      ('L','l40_%d'%T),'mov w%d,#40'%T,'ret']
    L,seq=place(items); allL.update(L); allseq+=seq
for T,P in sorted({(T,P) for s,T,P in info}):
    L,seq=place([('L','s%d_%d'%(T,P)),'mov x17,x%d'%P,'b {core%d}'%T]); allL.update(L); allseq+=seq
emit(allL,allseq,allL)
for s,T,P in info: code[s]=b(s,allL['s%d_%d'%(T,P)],True)
recs=sorted(code.items())
print(len(recs),'records; gaps used',gi[0])
write('Prologue Original Levels',recs,U)
