"""Follow the emitted ARM64 instructions between the PID hash and the common roaming routine.
The engine's army lookup and the earlier combined NG+ computation are supplied as inputs.
"""
from pathlib import Path
import sys,struct,capstone,itertools
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'out143/04007EF01F8AE000/Mods'
patch,=(folder/'exefs').glob('DB93*.ips')
import capstone
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)

data=patch.read_bytes()
i=5;r={}
while data[i:i+4]!=b'EEOF':
 a,n=struct.unpack_from('>IH',data,i);i+=6;assert n
 r[a-256]=data[i:i+n];i+=n
def ins(pc):
 return next(md.disasm(r[pc],pc))

def check(pid,part,joined,ng):
    h=0xcbf29ce484222325
    for c in pid.encode():h=(h*0x100000001b3&0xffffffffffffffff)^c
    pc=0x17becd0
    for _ in range(55):
        if pc==0x1711898:return True
        if pc==0x17c6a04:
            assert ins(pc+4).op_str=='w0, #0' and ins(pc+8).mnemonic=='ret'
            return False
        q=ins(pc)
        op=q.mnemonic
        args=q.op_str.split(', ')
        pc+=4
        if op in ('mov','movk') and args[0]=='x9':
            val=int(args[1][1:],0)
            if op=='mov':x9=val
            else:x9|=val<<int(args[2][5:],0)
        elif op=='cmp':
            if args==['x0','x9']:eq=h==x9
            else:
                assert args==['w8','#3']
                eq=w8==3
        elif op in ('b','b.eq','b.ne'):
            if op=='b' or eq==(op=='b.eq'):pc=int(args[0][1:],0)
        elif op=='cbz' and args[0]=='x8':
            assert x8 and int(args[1][1:],0)==0x17c6a04
        elif op=='cbnz':
            assert args[0] in ('w8','x0')
            if (w8 if args[0]=='w8' else x0):pc=int(args[1][1:],0)
        elif op=='bl':
            assert args==['#0x6ec820']
            x0=joined
        elif op=='adrp':
            assert q.op_str=='x8, #0x220a000'
            x8=0x220a000
        elif op=='ldr':
            if q.op_str=='x8, [x8, #0xb10]':
                assert x8==0x220a000
                x8=1
            elif q.op_str=='w8, [x8, #0x3c]':w8=part
            else:
                assert q.op_str=='w8, [sp, #0x38]'
                w8=ng
        else:assert op in ('add','str','mov'),q
    raise AssertionError('loop')
ids=['PID_FW_リンド','PID_ソレル','PID_FW_ライラー','PID_カーラ']
for pid,part,joined,ng in itertools.product(ids,range(4),range(2),range(2)):
    expected=pid==ids[3] or ((pid!=ids[0] or part==3) and bool(joined or ng))
    assert check(pid,part,joined,ng)==expected,(pid,part,joined,ng)
print('64 compiled branch cases passed',patch.name)
