"""Return Blade at the shared battle snapshot Atk call. x19 unit, x20 battle unit.
Read the current attack item exactly as 79EE24..88, including borrowed tomes.
Do not change effective might or the character's underlying stats."""
import os,sys,re,json,struct,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
BK=HERE/'bak_lindatk'
BK.mkdir(exist_ok=True)
P,=(HERE.parent/'out143').glob('04007EF01F8AE000/Mods/exefs/DB93*.ips')
os.chdir(HERE.parent/'exefs')
sys.path.insert(0,'.')
import gapasm
from gapasm import Gaps,b,mem,md
def assemble(t):
    raw=subprocess.check_output(['llvm-mc','-triple=aarch64','-show-encoding'],input=t,text=True)
    a=re.search(r'encoding: \[([^\]]+)\]',raw)
    return int.from_bytes(bytes(int(c,16) for c in a[1].split(',')),'little')
gapasm.asm=assemble
prev=P.read_bytes()
if not (BK/'base.ips').exists():shutil.copy2(P,BK/'base.ips')
log=BK/'written.json'
r={};i=5
while prev[i:i+4]!=b'EEOF':
    a,n=struct.unpack_from('>IH',prev,i);i+=6
    assert n and a not in r
    r[a]=prev[i:i+n];i+=n
if log.exists():
    for a in json.loads(log.read_text()):r.pop(a,None)
def encoded():
    return b'IPS32'+b''.join(struct.pack('>IH',k,len(r[k]))+r[k] for k in sorted(r))+b'EEOF'
site=0x79ef80  # after Channels' call at 79ef7c
assert next(md.disasm(bytes(mem[site:site+4]),site)).op_str=='w1, #1'
def lookup(name):
    h=0xcbf29ce484222325
    for c in name.encode():h=(h*0x100000001b3&0xffffffffffffffff)^c
    return [f'movz x8,#{h&65535}']+[f'movk x8,#{h>>j&65535},lsl #{j}' for j in (16,32,48)]+[
    'str x8,[sp,#16]','str wzr,[sp,#24]','add x0,sp,#24','add x1,sp,#16','bl @0x849560',
    'ldr w8,[sp,#24]','cbz w8,{end}','add x0,x19,#0x6d0','add x1,sp,#24','bl @0x8534f0']
items=[('L','start'),'ldr x8,[x19,#0x188]','cbz x8,{normal}','ldrb w8,[x8,#0x30]','cmp w8,#92','b.eq {lind}',
 ('L','normal'),'mov w1,#1','ret',('L','lind'),'stp x29,x30,[sp,#-48]!','str w0,[sp,#32]',
 'ldrh w8,[x20,#0x2c]','cbnz w8,{item}','ldr w8,[x20,#0x28]','cmp w8,#0','b.lt {end}',
 'add x9,x19,#0x33c','add x9,x9,x8,lsl #3','ldrh w8,[x9]',('L','item'),'cbz w8,{end}',
 'adrp x9,0x2209000','ldr x9,[x9,#0x9f8]','ldr x9,[x9,#0x40]','ldr x9,[x9,x8,lsl #3]',
 'ldrb w8,[x9,#0x48]','mov w9,#2','cbz w8,{stat}','sub w8,w8,#5','cmp w8,#1','b.hi {end}','mov w9,#1',
 ('L','stat'),'strb w9,[sp,#36]']+lookup('SID_個人スキル無効')+['cbnz w0,{end}']
for name,rate in [('FW_P_帰還の刃',25),('FW_帰還の刃＋',20),('FW_帰還の刃',15)]:
    items+=lookup('SID_'+name)+[f'mov w9,#{rate}','cbnz w0,{bonus}']
items+=['b {end}',('L','bonus'),'str w9,[sp,#40]','mov x0,x19','add x1,sp,#36','mov w2,#1','bl @0x6dec50',
 'ldr w9,[sp,#40]','cmp w0,#0','b.le {end}','mul w8,w0,w9','mov w9,#100','udiv w8,w8,w9',
 'ldr w9,[sp,#32]','add w9,w9,w8','str w9,[sp,#32]',('L','end'),'ldr w0,[sp,#32]','ldp x29,x30,[sp],#48','mov w1,#1','ret']
import fwsw
used=gapasm.used
gapasm.used=lambda: used((gapasm.R+'Mods/exefs/'+P.name,encoded()))
gaps=fwsw.make_gaps2(gapasm)(0,0)
# Same region and instruction boundaries as duel_code.py.
import numpy as np
occupied=gapasm.used()
words=np.frombuffer(bytes(mem[:0x600000]),dtype='<u4')
edges=np.diff(np.r_[0,(words==0).astype(np.int8),0])
for i,j in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)):
    a,n=int(i)*4,int(j-i)
    if a<0x100000 or n<5 or any(x in occupied for x in range(a,a+4*n)):continue
    prior=next(md.disasm(bytes(mem[a-4:a]),a-4),None)
    if prior and prior.mnemonic in ('ret','retab','b','br'):
        gaps.G.append(a);gaps.cap[a]=n
for lo in range(0x100000,0x600000,0x80000):
    group=[g for g in gaps.G if lo<=g<lo+0xf0000]
    if sum(gaps.cap[a]-1 for a in group)>=len(items):
        gaps.G=group
        break
else:raise RuntimeError('Insufficient verified code space')
labels,code=gaps.assemble(items)
code[site]=b(site,labels['start'],True)
for addr,w in code.items():
    a=addr+256
    assert not any(k<a+4 and a<k+len(v) for k,v in r.items()),hex(addr)
    r[a]=struct.pack('<I',w)
tmp=P.with_suffix('.lindtmp')
tmp.write_bytes(encoded())
os.replace(tmp,P)
log.write_text(json.dumps(sorted(a+256 for a in code)))
print(len(code),'words',hex(labels['start']))
