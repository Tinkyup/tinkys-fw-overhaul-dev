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
put(reg,reg+0x100)
put(reg+0x140,arr)
put(reg+0x148,arr+1871*8)
for i in range(1859,1867):
    a=items+256*(i-1859)
    put(arr+i*8,a)
    put(a+16,i)
    put(a+0x49,30+(i<1863))
put(row,vt+256)
put(vt+272,end+12)
def stub(u,p,*args):
    if p==0x719c00:
        assert get(0)==ext+0x570
        put(var+32,get(1))
    elif p==end+4:setr(0,unit)
    elif p==end+8:pass
    elif p==end+12:setr(0,category)
    elif p==0x6ea760:
        assert get(1)==unit
        setr(0,int(readn(get(0),2)!=blocked))
    elif p in (0x712270,0x715220,0x6daa20,0x6daad0):raise AssertionError(hex(p))
    else:return
    u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,stub)
roster=SK(work/(work/'latest.txt').read_text().strip()/'Outfit Unlock/romfs/GameData/Costume_P2.bin')
for pid in roster.rows:
    put(ext+0x570,fnv('衣装_'+pid[4:]))
    choices=[0,1,2]+[3,4]*(pid in P3_PIDS)+[5]*(pid in PIDS)
    if pid in ('PID_ベルトラン','PID_オルヘル'):assert len(choices)==6
    if pid=='PID_アウロラ':assert choices==[0,1,2,5]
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
        assert get(23)==i and get(1) in (0x1c7474b,0x1c7476c,0x1c74789,0x1b01d6b,0x1af2319,0x1b191f2)
def call(pc):
    setr(0,row)
    u.reg_write(UC_ARM64_REG_LR,end)
    run(pc,end)
u.mem_write(unit+0x33c,bytes(range(48)))
for category,start,base,shift in [(30,1863,0x14e7ff0,8),(31,1859,0x14e82e0,12)]:
    for blocked in (start,0):
        put(row+8,row+256);put(row+16,row+256);put(row+24,row+352)
        setr(0,unit);setr(19,row)
        run(0x14e14b4,0x14e235c)
        assert [readn(a,2) for a in range(row+256,readn(row+16,8),24)]==[i for i in range(start,start+4) if i!=blocked]
    for i in range(5):
        prev=readn(var+32)
        item=readn(arr+8*(start+i-1),8) if i else 0
        setr(1,item);call(base+80)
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
    put(obj+8,row+512+offset)
    put(obj+16,row+536+offset)
    put(row+512+offset,start)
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
assert t.keys==[fnv(k) for k in ('IID_衣装B_アガルタ系','特別衣装','IID_耳C_イヌ','獣耳装備','FWALT','FWT3')]
print(len(roster.rows),'roster entries, bidirectional indices, cosmetic filters, read/write and model keys passed')
