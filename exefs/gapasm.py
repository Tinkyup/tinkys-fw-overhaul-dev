"""Tiny label assembler that lays code out over the 7-word padding gaps (6 instructions + a chain branch)."""
import sys,struct,re,json
sys.path.insert(0,'.')
from build_varpatches import used,R
exec(open('charge_nocam.py').read().split("HOOK=")[0])
COND={'eq':0,'ne':1,'hs':2,'lo':3,'mi':4,'pl':5,'vs':6,'vc':7,'hi':8,'ls':9,'ge':10,'lt':11,'gt':12,'le':13}
class Gaps:
    def __init__(s,lo=0x600000,hi=0x800000):
        U=used()
        s.G=[a for a,l in json.load(open('gaps_free.json')) if l>=7 and lo<a<hi and not any((a+k) in U for k in range(28))]
        s.G=[a for a in s.G if next(md.disasm(bytes(mem[a-4:a]),a-4)).mnemonic in ('ret','retab','b','br')]
        s.i=0
    def assemble(s,items):
        """items: ('L',name) | text. Branch targets: {label} or @0xADDR. returns (labels, {addr:word})"""
        seq=[]; labels={}; pend=[]; g=None; k=6
        for it in items:
            if isinstance(it,tuple): pend.append(it[1]); continue
            if k==6:
                ng=s.G[s.i]; s.i+=1
                if g is not None: seq.append((g+24,'b @%#x'%ng))
                g=ng; k=0
            a=g+4*k; k+=1
            for p in pend: labels[p]=a
            pend=[]; seq.append((a,it))
        assert not pend
        out={}
        for a,t in seq:
            t=re.sub(r'\{(\w+)\}',lambda m:'@%#x'%labels[m.group(1)],t)
            m=re.match(r'(bl?) @(0x[0-9a-f]+)$',t)
            if m: out[a]=b(a,int(m.group(2),16),m.group(1)=='bl'); continue
            m=re.match(r'adrp x(\d+),(0x[0-9a-f]+)$',t)
            if m: out[a]=adrp(a,int(m.group(2),16),int(m.group(1))); continue
            m=re.match(r'(cbz|cbnz) ([wx])(\d+),@(0x[0-9a-f]+)$',t)
            if m:
                d=int(m.group(4),16); assert abs(d-a)<0xff000
                out[a]=cbz(a,d,int(m.group(3)),m.group(2)=='x')|(0x01000000 if m.group(1)=='cbnz' else 0); continue
            m=re.match(r'b\.(\w\w) @(0x[0-9a-f]+)$',t)
            if m:
                d=int(m.group(2),16); assert abs(d-a)<0xff000
                out[a]=bcond(a,d,COND[m.group(1)]); continue
            out[a]=asm(t)
        for a in out: assert struct.unpack_from('<I',mem,a)[0]==0,hex(a)
        return labels,out
def write_ips(folder,code):
    import os
    ips=bytearray(b'IPS32')
    for a in sorted(code): ips+=struct.pack('>IH',a+0x100,4)+struct.pack('<I',code[a])
    ips+=b'EEOF'
    os.makedirs(R+folder+'/exefs',exist_ok=True); open(R+folder+'/exefs/%s.ips'%bid,'wb').write(ips)
def show(code,start,limit=80):
    m=bytearray(mem)
    for a,wd in code.items(): struct.pack_into('<I',m,a,wd)
    todo=[start]; done=set(); n=0
    while todo and n<limit:
        a=todo.pop(0)
        while a not in done and n<limit:
            done.add(a); i=next(md.disasm(bytes(m[a:a+4]),a)); print('  %08x %s %s'%(a,i.mnemonic,i.op_str)); n+=1
            if i.mnemonic in('ret','retab'): break
            if i.mnemonic=='b':
                t=int(i.op_str[1:],16)
                if t not in code: break
                a=t; continue
            if i.mnemonic in('cbz','cbnz') or i.mnemonic.startswith('b.'): todo.append(int(i.op_str.split('#')[-1],16))
            a+=4
