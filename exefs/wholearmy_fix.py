"""Enemy Levels Whole Army: replace the NOP at 0x718694 (which made the whole 'Part changed' setup run at every chapter
start) with a stub that only refreshes the base level when the Part did not change."""
import sys,struct,re,json,glob
sys.path.insert(0,'.')
from build_varpatches import used,R
exec(open('charge_nocam.py').read().split("HOOK=")[0])
F=glob.glob(R+'Enemy Levels Whole Army/exefs/*.ips')[0]
d=open(F,'rb').read(); assert d[:5]==b'IPS32' and d[-4:]==b'EEOF'; body=d[5:-4]; o=0; recs=[]
while o<len(body):
    a,l=struct.unpack_from('>IH',body,o); recs.append((a-0x100,body[o+6:o+6+l])); o+=6+l
SITE=0x718694
old=[x for a,x in recs if a==SITE]; assert len(old)==1 and old[0]==struct.pack('<I',asm('nop')),old
assert struct.unpack_from('<I',mem,SITE)[0]==asm('tbnz w24,#0,0x124') or True
ins=next(md.disasm(bytes(mem[SITE:SITE+4]),SITE)); assert (ins.mnemonic,ins.op_str)==('tbnz','w24, #0, #0x7187b8'),ins.op_str
U=used()
G=[a for a,l in json.load(open('gaps_free.json')) if l>=7 and 0x600000<a<0x800000 and not any((a+k) in U for k in range(28))]
G=[a for a in G if next(md.disasm(bytes(mem[a-4:a]),a-4)).mnemonic in ('ret','retab','b','br')]
items=['tbnz w24,#0,{same}','b @0x718698',('L','same'),
       'adrp x8,0x220a000','ldr x8,[x8,#0xb10]','cbz x8,{out}',
       'ldr x0,[x8,#0x18]','cbz x0,{out}',
       'bl @0x122f8e0',
       'cmp w0,#1','b.lt {out}',
       'adrp x8,0x220a000','ldr x8,[x8,#0xb10]','cbz x8,{out}',
       'str w0,[x8,#0x44]',
       ('L','out'),'b @0x7187b8']
# layout over 7-word gaps (6 + chain)
seq=[]; labels={}; pend=[]; g=None; k=6; gi=0
for it in items:
    if isinstance(it,tuple): pend.append(it[1]); continue
    if k==6:
        ng=G[gi]; gi+=1
        if g is not None: seq.append((g+24,'b @%#x'%ng))
        g=ng; k=0
    a=g+4*k; k+=1
    for p in pend: labels[p]=a
    pend=[]; seq.append((a,it))
START=seq[0][0]
def enc(t,a):
    t=re.sub(r'\{(\w+)\}',lambda m:'@%#x'%labels[m.group(1)],t)
    m=re.match(r'(bl?) @(0x[0-9a-f]+)$',t)
    if m: return b(a,int(m.group(2),16),m.group(1)=='bl')
    m=re.match(r'adrp x(\d+),(0x[0-9a-f]+)$',t)
    if m: return adrp(a,int(m.group(2),16),int(m.group(1)))
    m=re.match(r'(cbz|cbnz) ([wx])(\d+),@(0x[0-9a-f]+)$',t)
    if m: return cbz(a,int(m.group(4),16),int(m.group(3)),m.group(2)=='x')|(0x01000000 if m.group(1)=='cbnz' else 0)
    m=re.match(r'b\.lt @(0x[0-9a-f]+)$',t)
    if m: return bcond(a,int(m.group(1),16),0xb)
    m=re.match(r'tbnz w(\d+),#(\d+),@(0x[0-9a-f]+)$',t)
    if m:
        assert abs(int(m.group(3),16)-a)<0x7000
        return 0x37000000|(int(m.group(2))<<19)|((((int(m.group(3),16)-a)>>2)&0x3fff)<<5)|int(m.group(1))
    return asm(t)
new=[(a,struct.pack('<I',enc(t,a))) for a,t in seq]
for a,x in new: assert struct.unpack_from('<I',mem,a)[0]==0 and not any((a+k) in U for k in range(4)),hex(a)
recs=[(a,x) for a,x in recs if a!=SITE]+[(SITE,struct.pack('<I',b(SITE,START)))]+new
m2=bytearray(mem)
for a,x in recs: m2[a:a+len(x)]=x
a=SITE; n=0
print('%08x %s'%(a,' '.join((lambda i:(i.mnemonic,i.op_str))(next(md.disasm(bytes(m2[a:a+4]),a))))))
for a,t in seq:
    i=next(md.disasm(bytes(m2[a:a+4]),a)); print('  %08x %s %s'%(a,i.mnemonic,i.op_str))
out=b'IPS32'+b''.join(struct.pack('>IH',a+0x100,len(x))+x for a,x in sorted(recs))+b'EEOF'
open(F,'wb').write(out); print(len(recs),'records')
