"""Part 3 status at 911b0c normally requires a prior route clear for this PID.
Only allow playable Lind to count as available on NG+ without a personal clear.
The unjoined path is reached only after the native part, flags and lost-unit checks.
Do not touch clear data or the global clear lookup."""
import os,sys,re,json,struct,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
BK=HERE/'bak_lindclear'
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

site=0x911b0c
assert next(md.disasm(bytes(mem[site:site+4]),site)).op_str=='#0x8f1b20'
def constant(reg,text):
    h=0xcbf29ce484222325
    for c in text.encode():h=(h*0x100000001b3&0xffffffffffffffff)^c
    return [f'movz {reg},#{h&65535}']+[f'movk {reg},#{h>>j&65535},lsl #{j}' for j in (16,32,48)]
items=[('L','start'),'ldr x8,[x1]']+constant('x9','PID_FW_リンド')+[
    'cmp x8,x9','b.ne {native}',
    'stp x29,x30,[sp,#-48]!','stp x0,x1,[sp,#16]',
    'adrp x8,0x220a000','ldr x8,[x8,#0xb10]','cbz x8,{fallback}',
    'ldr x0,[x8,#0x30]','cbz x0,{fallback}']+constant('x9','FW_周回')+[
    'str x9,[sp,#32]','add x1,sp,#32','bl @0x65cd00','cbz x0,{fallback}',
    'ldr w8,[x0,#0x20]','cbz w8,{fallback}',
    'mov w0,#1','ldp x29,x30,[sp],#48','ret',
    ('L','fallback'),'ldp x0,x1,[sp,#16]','ldp x29,x30,[sp],#48',
    ('L','native'),'b @0x8f1b20']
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
