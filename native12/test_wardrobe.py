"""Run installed candidate chooser instructions against mock UI objects."""
import test_outfits as t
from test_outfits import *
from tables12 import SK
u.mem_write(0x1a76000,(root/'deliver195/patch12/seg11').read_bytes())
menu,controller,vt,unit,row,reg,arr,items=range(0x2500000,0x2580000,0x10000)
end=0x2630000
def readn(a,n=4):return int.from_bytes(u.mem_read(a,n),'little')
put(0x22c9748,menu)
put(menu+8,controller)
put(controller,vt)
put(vt+32,end+4)
put(vt+16,end+8)
put(unit+0x188,person)
put(0x21b05e0,reg)
put(0x21afcd0,reg+0x300)
put(reg+0x300,reg+0x400)
put(reg,reg+0x100)
put(reg+0x140,arr)
put(reg+0x148,arr+1871*8)
for i in range(1859,1867):
    a=items+256*(i-1859)
    put(arr+i*8,a)
    put(a+16,i-1859)
    put(a+0x49,30+(i<1863))
put(row,vt+256)
put(vt+272,end+12)
def stub(u,p,*args):
    # Unicorn does not implement the authenticated return in vector growth.
    if p in (0x14e3dac,0x1739c98,0x1813720,0x18137c0,0x1739ca0):
        u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
        return
    if p==0x719c00:
        assert get(0)==ext+0x570
        put(var+32,get(1))
    elif p==end+16:setr(0,1)
    elif p==end+4:setr(0,unit)
    elif p==end+8:pass
    elif p==end+12:setr(0,category)
    elif p==0x652310:setr(0,row+0x1000+get(1)*16)
    elif p==0x1a730b0:pass
    elif p in (0x6ea760,0x712270,0x715220,0x6daa20,0x6daad0):raise AssertionError(hex(p))
    else:return
    u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,stub)
u.hook_add(UC_HOOK_INTR,lambda u,n,*args:sys.exit(hex(u.reg_read(UC_ARM64_REG_PC))))
roster=SK(work/(work/'latest.txt').read_text().strip()/'Outfit Unlock/romfs/GameData/Costume_P2.bin')
for pid in roster.rows:
    put(ext+0x570,fnv('衣装_'+pid[4:]))
    war=pid=='PID_ベルトラン'
    choices=[1,2]+[5]*(pid in PIDS and not war)
    periods=[3,5,4] if war else [3,4]
    put(var+32,0x3200)
    for i in list(range(len(choices)))+list(reversed(range(len(choices)))):
        setr(0,ext+0x570);setr(20,i)
        run(0x181558c,0x1815594)
        assert readn(var+32)==0x3200+choices[i],(pid,i,readn(var+32))
        setr(1,ext+0x570);setr(19,row)
        run(0x18151bc,0x18151d8)
        assert (get(8),get(9))==(i,len(choices)-1)
        setr(1,ext+0x570)
        run(0x1815360,0x181539c)
        assert get(23)==i and get(1)==[0x1c7476c,0x1c74789,0x1b191f2][i]
        setr(0,person)
        run(0x14e369c,0x14e3720)
        assert get(0)==int(i==1 and pid in P3_PIDS),(pid,i)
        if not get(0):continue
        for j,v in enumerate(periods):
            put(row+96,len(periods)-1+(j<<32))
            setr(0,row);setr(1,j)
            run(0x1814d70,0x1814d78)
            setr(0,ext+0x570)
            u.reg_write(UC_ARM64_REG_LR,0x1814dcc)
            run(0x1814dc8,0x1814dcc)
            assert readn(var+32)==0x3200+v
            setr(1,ext+0x570)
            run(0x18149ec,0x1814a24)
            assert (get(8),get(9))==(j,len(periods)-1)
            setr(1,ext+0x570)
            run(0x1814b74,0x1814b90)
            setr(23,get(22))
            run(0x1814bc8,0x1814be8)
            assert get(1)=={3:0x1b01d6b,4:0x1af2319,5:0x1c7474b}[v]
            setr(1,ext+0x570)
            run(0x1815360,0x181539c)
            assert get(23)==1
# Run the common arrow handlers, native stepper, virtual setter and refresh.
put(0x21b52f8,menu+0x180);put(menu+0x180,menu)
ui=0x25b0000
put(ui,vt+1024);put(vt+1024+0x1d0,end+16);put(vt+1024+0x258,0x1814d60)
put(ext+0x570,fnv('衣装_ベルトラン'))
put(var+32,0x3003)
put(ui+96,2)
for mapped in (False,True):
    put(ui+112,ui+512);put(ui+120,ui+512+12*mapped)
    put(ui+512,2<<32);put(ui+520,1)
    for pc,order in [(0x1813690,[1,2,0]),(0x1813730,[2,1,0])]:
        for j in order:
            setr(0,ui);setr(1,1)
            u.reg_write(UC_ARM64_REG_LR,end)
            run(pc,end)
            assert readn(ui+100)==j and readn(var+32)==0x3000+[3,5,4][j],(j,readn(var+32))
            setr(1,ext+0x570)
            run(0x1814b74,0x1814b90)
            assert get(22)==j
def call(pc):
    setr(0,row)
    u.reg_write(UC_ARM64_REG_LR,end)
    run(pc,end)
u.mem_write(unit+0x33c,bytes(range(48)))
for category,start,base,shift in [(30,1863,0x14e7ff0,8),(31,1859,0x14e82e0,12)]:
    for ish in (False,True):
        put(ext+0x570,fnv('衣装_イシュマール' if ish else '衣装_ジュラ'))
        for a in (8,16,24):put(row+a,0)
        setr(0,unit);setr(19,row)
        u.emu_start(0x14e14b4,0x14e235c,count=30000)
        assert u.reg_read(UC_ARM64_REG_PC)==0x14e235c
        entries=range(readn(row+8,8),readn(row+16,8),24)
        assert [readn(a,2) for a in entries]==[i for i in range(start,start+4) if ish or i!=1859]
        put(menu+0x120,row);setr(0,menu)
        run(0x1813bb0,0x1813bd4)
        assert get(0)==1
    for i in range(5):
        prev=readn(var+32)
        item=readn(arr+8*(start+i-1),8) if i else 0
        put(vt+288,base+80)
        setr(0,menu);setr(1,i)
        run(0x1814510,0x18145c0)
        assert readn(var+32)==(prev&~(7<<shift))|(i<<shift)
        call(base)
        assert get(0)==item
        call(0x14e0240);call(0x14e2f40)
        assert u.mem_read(unit+0x33c,48)==bytes(range(48))
from collections import deque
history=deque(maxlen=14)
u.hook_add(UC_HOOK_CODE,lambda u,p,*args:history.append(hex(p)))
u.hook_add(UC_HOOK_MEM_INVALID,lambda u,a,p,*args:print(history,hex(p),hex(u.reg_read(UC_ARM64_REG_PC))))
# Confirm guards the native rollback. Cancel restores all three changes.
put(0x21b52f8,menu+0x180)
put(menu+0x180,menu)
for offset,base in [(24,0x14e7ff0),(40,0x14e82e0)]:
    a=row+0x4000+offset*16
    put(row+offset*8+8,a);put(row+offset*8+16,a+96)
    for j in range(4):
        put(a+j*24,(1863 if offset==24 else 1859)+j)
        put(a+j*24+16,j+1)
    put(menu+offset,row+offset*8)
    put(row+offset*8,vt+offset*8+512)
    put(vt+offset*8+544,base+80)
    put(vt+offset*8+528,end+12)
put(menu+88,readn(arr+8*1864,8))
put(menu+96,readn(arr+8*1861,8))
put(var+32,0x1101)
u.mem_write(menu+80,bytes([0,0,5]))
setr(0,menu);u.reg_write(UC_ARM64_REG_LR,end)
run(0x14e25a0,end)
assert readn(var+32)==0x3205
assert u.mem_read(unit+0x33c,48)==bytes(range(48))
put(var+32,0x1101)
u.mem_write(menu+80,bytes(1))
for pc in [0x14e2f40]:
    setr(0,menu);u.reg_write(UC_ARM64_REG_LR,end)
    run(pc,end)
assert readn(var+32)==0x1101 and readn(menu+80,1)==2
# Native 14e33d0 rebuilds both vectors then snapshots the committed values.
for offset,start in [(24,1863),(40,1859)]:
    obj=row+offset*8
    put(obj+8,row+512+offset*4)
    put(obj+16,row+536+offset*4)
    put(row+512+offset*4,start);put(row+528+offset*4,1)
    put(vt+offset*8+536,0x14e7ff0 if offset==24 else 0x14e82e0)
setr(0,menu)
u.emu_start(0x14e2ae0,0x14e2c0c,count=3000)
assert readn(menu+82,1)==1 and readn(menu+88,8)==readn(arr+1863*8,8)
u.reg_write(UC_ARM64_REG_SP,0x2400000)
u.mem_write(menu+80,bytes(1))
for pc in [0x14e25a0]:
    setr(0,menu);u.reg_write(UC_ARM64_REG_LR,end)
    run(pc,end)
assert readn(var+32)==0x1101 and u.mem_read(unit+0x33c,48)==bytes(range(48))
put(var+32,0x3205)
setr(19,person);setr(24,0x224a000);setr(23,0x2259000)
t.keys=[]
run(0x7f03f8,0x7f03fc)
assert t.keys==[fnv(k) for k in ('IID_衣装B_アガルタ系','特別衣装','IID_耳C_イヌ','獣耳装備')]
for v in range(6):
    for dress in range(5):
        data=v+(dress<<8)
        put(var+32,data);setr(0,var)
        run(0x7f03a4,0x7f03a8)
        assert get(8)==(1 if dress or v==1 else 2)
        t.keys=[]
        run(0x7f03f8,0x7f03fc)
        if dress:
            assert t.keys==[fnv('IID_衣装'+['A_ソレル系','B_アガルタ系','C_ハルハリ系','D_戦士系'][dress-1]),fnv('特別衣装')]
        elif v==5:assert t.keys==[fnv('FWALT'),fnv('FWT3')]
        assert readn(var+32)==data
print(len(roster.rows),'roster entries, bidirectional indices, cosmetic filters, read/write and model keys passed')
