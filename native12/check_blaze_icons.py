"""Audit installed gauge selectors. No changes to abilities or saves."""
from tables12 import *
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X21,UC_ARM64_REG_X29,UC_ARM64_REG_LR,UC_ARM64_REG_PC

oc=game/'ObeliskChamber-0.2.0'
main=(oc/'exefs/main').read_bytes()
assert main[64:84].hex().upper()==build and not main[12]&7
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
u.mem_map(0,0x2400000)
for off in (16,32,48):
    p,a,n=struct.unpack_from('<III',main,off)
    u.mem_write(a,main[p:p+n])

def quad(a):
    return struct.unpack('<Q',u.mem_read(a,8))[0]
def string(a):
    return bytes(u.mem_read(a,80)).split(b'\0')[0].decode()
system=decode((oc/'mods/Mods/romfs/Layout/Textures/Icon_System.arc.zst').read_bytes())
icons=[string(quad(0x21870a0+i*8)) for i in range(4)]
assert icons==['','IconOverBlaze_HellPoint','IconOverBlaze_HeavenPoint','IconOverBlaze_MachinePoint']
assert all(k.encode()+b'^' in system or k.encode()+b'\0' in system for k in icons[1:])
gd=oc/'mods/Mods/romfs/GameData'
p=SK(gd/'Person.bin')
s=SK(gd/'Skill.bin')
types=('SID_冥府値','SID_天門値','SID_機構値')
# Bootstrap stores these three handles at 0x2259918/20/1c. Mock only
# membership in the unit skill collection, run the installed selector.
handles={}
for k,addr in zip(types,[0x2259918,0x2259920,0x225991c]):
    assert k in s.rows
    handles[addr&0x7fff]=k
    u.mem_write(addr,struct.pack('<I',addr&0x7fff))
def contains(u,pc,size,_):
    key=struct.unpack('<I',u.mem_read(u.reg_read(UC_ARM64_REG_X1),4))[0]
    u.reg_write(UC_ARM64_REG_X0,int(handles[key] in active))
    u.emu_stop()
# Resume after each membership call with the result. No UI drawing.
u.hook_add(UC_HOOK_CODE,contains,begin=0x853790,end=0x853790)
def selector():
    u.reg_write(UC_ARM64_REG_X29,0x2310000)
    pc=0x190d7e4
    for _ in range(4):
        u.emu_start(pc,0x190d850,count=50)
        if u.reg_read(UC_ARM64_REG_PC)==0x190d850:return u.reg_read(UC_ARM64_REG_X21)
        pc=u.reg_read(UC_ARM64_REG_LR)
    raise AssertionError('selector changed')

for i in range(4):
    active=set(types[i-1:i]) if i else set()
    assert selector()==i
rows=[]
for pid in p.rows:
    if not p.get(pid,3)&1:continue
    active=set(p.get(pid,13))
    pending=list(active)
    while pending:
        k=pending.pop()
        if k not in s.rows:continue
        for v in s.get(k,119) or []:
            if v not in active:active.add(v);pending.append(v)
    i=selector()
    status='typed' if i else 'immune' if 'SID_汚染無効' in active else 'review'
    rows.append((pid,i,icons[i],status))
report('blaze-icons.csv','PID Gauge Icon Status',rows)
print(collections.Counter(r[-1] for r in rows))
print('Missing gauge type without forced immunity:',[r[0] for r in rows if r[-1]=='review'])
