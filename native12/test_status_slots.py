"""Emulate the personal/class row overlap and both teardown paths."""
from test_level import *
from relocate import read
addresses={int(r['Old'],16):int(r['New'],16) for r in read('relocations.csv') if r['Word']}
def get(i):return u.reg_read(UC_ARM64_REG_X0+i)
def ptr(p):return int.from_bytes(u.mem_read(p,8),'little')
def run(p,end):
    u.emu_start(p,end,count=300)
    assert u.reg_read(UC_ARM64_REG_PC)==end
page=0x2410000
personal=[page+0x1000+i*256 for i in range(3)]
jobs=[page+0x2000+i*256 for i in range(4)]
put(page+0x530,personal[0])
for i in (1,2):put(personal[0]+64+8*i,personal[i])
for i in range(3):put(page+0x540+8*i,jobs[i])
put(jobs[2]+72,0x6c63634f5f776569)
setr(25,page)
setr(22,jobs[3])
for p,v in [(0x75cce4,0),(0x766f14,jobs[3])]:
    q=addresses[p]
    run(q,q+8)
    assert ptr(jobs[2]+72)==v and ptr(personal[0]+72)==personal[1]
for i in range(4):
    setr(19,page+0x540)
    setr(8,i)
    run(0x165dbd8,0x165dbdc)
    assert get(22)==jobs[i]
    setr(9,page)
    setr(10,i+1)
    setr(11,page+8*i)
    run(0x16620fc,0x1662100)
    assert get(20)==jobs[i]
deleted=[]
def release(u,pc,*args):
    if pc==page+0x4000:
        deleted.append(get(0))
        u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,release)
for row in jobs+personal:put(row,page+0x3000)
put(page+0x3008,page+0x4000)
setr(19,page)
u.reg_write(UC_ARM64_REG_SP,0x2400000)
for pc,row in [(0x16597d4,jobs[2]),(0x1659834,personal[0])]:
    run(pc,pc+4)
    assert get(0)==row and not ptr(row+72)
assert sorted(deleted)==sorted([jobs[3],*personal[1:]])
print('Independent status rows, all four class reads and both destructors passed')
