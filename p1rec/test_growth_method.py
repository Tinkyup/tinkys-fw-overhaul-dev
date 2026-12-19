"""Emulate the shipped ARM64 hooks with stand-ins for the variable store and UI."""
from pathlib import Path
import sys,struct
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
emu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
emu.mem_map(0,0x2800000)
wr=emu.mem_write
def put(a,v,n=8):wr(a,v.to_bytes(n,'little'))
def get(a,n=8):return int.from_bytes(emu.mem_read(a,n),'little')
def x(n,v=None):
    r=getattr(sys.modules['unicorn.arm64_const'],'UC_ARM64_REG_X'+str(n))
    if v is not None:emu.reg_write(r,v)
    return emu.reg_read(r)
wr(0,(root/'exefs/main.mem').read_bytes())
path=next((root/sys.argv[1]/'04007EF01F8AE000/Mods/exefs').glob('DB93*.ips'))
raw=path.read_bytes()
i=5
while raw[i:i+4]!=b'EEOF':
    a,z=struct.unpack_from('>IH',raw,i);i+=6
    wr(a-256,raw[i:i+z]);i+=z
menu,handles,store,val,rng,unit=[0x2300000+i*0x2000 for i in range(6)]
handle=handles+70*40
for a,v in [(menu+8,menu),(menu+0x150,menu),(0x2238620,handles),(handle,17),
            (0x220ab10,store),(store+48,store+80),(0x216af10,rng),(unit+448,12345)]:
    put(a,v)
# Unicorn does not implement authenticated returns. Use plain RET in the test VM.
put(0x719a38,0xd65f03c0,4)
put(0x2280318,0)
put(0x216a778,unit)
calls=[]
def intercept(u,pc,*args):
    if pc==0x65cd00:
        assert x(1)==handle and x(0)==store+80
        x(0,val)
    elif pc==0x719980:
        assert x(0)==handle
        calls.append(pc)
        return
    elif pc==0xa60820:
        assert x(1)==unit+current*64
        x(0,unit+0x800)
    elif pc==0x1594f20:
        assert bytes(emu.mem_read(x(1),6))==b'T_Txt\0' and x(0)==menu
        x(0,menu+0x500)
    elif pc==0x15915b0:
        assert x(0)==menu and x(1)==1
    elif pc==0x9ec300:
        assert x(0)==70 and 1<=x(1)<=3
        x(0,val+0x100*x(1))
    elif pc in [0x1a41ed0,0x1a41ee0]:
        assert x(0)==0x21a6898
    elif pc in [0x19658c0,0x1965380,0x19643a0]:
        assert x(0)==menu
    else:return
    calls.append(pc)
    u.reg_write(UC_ARM64_REG_PC,x(30))
emu.hook_add(UC_HOOK_CODE,intercept)
def run(start,end):
    calls.clear()
    emu.reg_write(UC_ARM64_REG_SP,0x24f0000)
    x(30,0x230f000)
    emu.ctl_flush_tb()
    emu.emu_start(start,end,count=500)
    assert emu.reg_read(UC_ARM64_REG_PC)==end,(hex(start),hex(emu.reg_read(UC_ARM64_REG_PC)))
    assert emu.reg_read(UC_ARM64_REG_SP)==0x24f0000
# Exercise the native enable predicate and each exit of the new branch.
put(0x1965288,0xd65f03c0,4)
for kind in (1,68,69,71):
    put(menu+96,kind,1)
    x(0,menu)
    run(0x1965078,0x196507c)
    assert x(20)==kind
put(menu+96,70,1)
for mode in [0,1,2,3,4,255]:
    put(val+32,mode,4)
    x(0,menu)
    run(0x1965060,0x230f000)
    assert x(0)==1
    current=mode if 1<=mode<=3 else 2
    for start,end,delta in [(0x19791f0,0x19640bc,1),(0x19640fc,0x19642a4,1),
                            (0x196c46c,0x230f000,1),(0x196d0f8,0x230f000,-1)]:
        put(val+32,mode,4)
        x(0,menu)
        run(start,end)
        assert get(val+32,4)==(current-1+delta)%3+1 and calls.count(0x719980)==1
        assert x(0)==(1 if end==0x230f000 else 13)
    put(val+32,mode,4)
    x(22,70);x(1,mode)
    x(20,menu)
    run(0x1964424,0x1964860)
    assert x(3)==0 and x(2)==0
    run(0x1964b40,0x1964b50)
    assert x(1)==0x1ae3d4d
    for j in range(1,4):put(val+0x100*j+40,unit+j*64)
    x(22,70)
    run(0x1965990,0x1965a94)
    assert (x(0),x(1),x(2))==(menu+0x500,unit+0x800,0)
    x(0,55);x(8,store)
    run(0x6e26d0,{1:0x6e26ec,2:0x6e26d4,3:0x6e2710}[current])
    assert (x(0),x(8),x(23))==(55,store,current)
    if current==1:continue
    wr(rng,struct.pack('<4I',17,19,23,29))
    for _ in range(3):
        state=bytes(emu.mem_read(rng,16))
        a,b,c,d=struct.unpack('<4I',state)
        t=(a^(a<<11))&0xffffffff
        new=t^(t>>8)^d^(d>>19)
        x(0,unit);x(1,menu)
        run(0x8ce64c,0x8ce650)
        assert (x(0),x(1))==(unit,menu)
        if current==3:
            assert calls==[0x1a41ed0,0x1a41ee0] and x(19)==new&0x7fffffff
            assert bytes(emu.mem_read(rng,16))==struct.pack('<4I',b,c,d,new)
        else:assert x(19)==12345 and not calls and bytes(emu.mem_read(rng,16))==state
for kind in [1,68,69]:
    put(menu+96,kind,1)
    x(20,menu);x(22,kind)
    run(0x1964b40,0x1964b50)
    assert x(1)==0x1ae3d4d
    run(0x1965990,0x1965994)
    assert x(0)==kind
    for a in [0x19791f4,0x196c470,0x19716a8]:
        x(8,kind)
        run(a,a+4)
        assert bool(emu.reg_read(UC_ARM64_REG_NZCV)&(1<<30))==(kind==68)
print(path,'Growth Method input, display, dispatch and per-level RNG passed')
