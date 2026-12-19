"""Execute the two migrated world-map clamp sites with an invalid x19."""
from tables12 import *
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
dest=work/(work/'latest.txt').read_text().strip()
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
u.mem_map(0,0x3000000)
u.mem_write(0,(root/'deliver195/patch12/seg10').read_bytes())
def put(p,v):u.mem_write(p,struct.pack('<Q',v))
def setr(i,v):u.reg_write(UC_ARM64_REG_X0+i,v)
for file in ['relocations','extra-words']:
    with (work/(file+'.csv')).open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['Module'].startswith('Mods/') and r['Word']:
                u.mem_write(int(r.get('New',r.get('Address')),16),struct.pack('<I',int(r['Word'],16)))
unit,person,var=0x2300000,0x2310000,0x2320000
put(unit+0x188,person)
put(0x224ab10,var)
def intercept(u,pc,*args):
    if pc==0x65cd00:
        key=int.from_bytes(u.mem_read(u.reg_read(UC_ARM64_REG_X1),8),'little')
        assert key in (0x6ba9f673e109044c,0x00b241f5491e9447,0xf9f8f6b5886c23a0),hex(key)
        setr(0,var if key==0x6ba9f673e109044c else 0)
        u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,intercept)
for name in ['Person','Person_P2']:
    people=SK(dest/'Mods/romfs/GameData'/(name+'.bin'))
    for pid in ['PID_アウロラ','PID_ジュラ','PID_スミルノス']:
        o=people.o(pid)
        u.mem_write(person,bytes(people.K.data[o:o+people.t['rs']]))
        assert people.get(pid,3)&1
        for cap,start,end in ((0,1,2),(0,98,99),(0,99,99),(1,99,100),(1,128,129),(1,254,255)):
            put(var+32,cap)
            put(unit+0x1f2,start)
            u.reg_write(UC_ARM64_REG_SP,0x2400000)
            setr(19,0xffffffffffffffff)
            setr(28,unit)
            setr(22,start+1)
            setr(8,0)
            setr(10,255)
            stop=0x6d7670 if end!=start else 0x6d7690
            u.emu_start(0x6d7634,stop,count=1800)
            assert u.reg_read(UC_ARM64_REG_PC)==stop
            assert u.mem_read(unit+0x1f2,1)[0]==end
            assert u.reg_read(UC_ARM64_REG_X8)==end,(pid,start,end,u.reg_read(UC_ARM64_REG_X8))
            assert u.reg_read(UC_ARM64_REG_SP)==0x2400000
print('36 world-map level checks passed on main and P2 people')

# Real personal rates with a neutral class and no active modifiers.
f=IsFile((dest/'Mods/romfs/GameData/Growth.bin').read_bytes())
h=f.find_label('EID_ユニットレベル')
assert struct.unpack_from('<H',f.data,h+18)[0]==255
for l in range(2,256):assert struct.unpack_from('<BxH',f.data,f.ptr[h+32][1]+40*(l-1)+32)==(l,100)
job=0x2330000
for name in ['Person','Person_P2']:
 people=SK(dest/'Mods/romfs/GameData'/(name+'.bin'))
 for pid in ['PID_アウロラ','PID_ジュラ','PID_スミルノス']:
  o=people.o(pid)
  u.mem_write(person,bytes(people.K.data[o:o+people.t['rs']]))
  for i in range(9):
   put(var+32,0)
   put(job-8,i)
   u.reg_write(UC_ARM64_REG_SP,0x2400000)
   for j,v in enumerate([unit,job-8,person,job,0]):setr(j,v)
   u.emu_start(0x6d77a0,0x6d77ec,count=5000)
   assert u.reg_read(UC_ARM64_REG_PC)==0x6d77ec
   assert u.reg_read(UC_ARM64_REG_X9)==struct.unpack_from('<H',people.K.data,o+0x21c+2*i)[0]>0
print('54 growth checks passed')
