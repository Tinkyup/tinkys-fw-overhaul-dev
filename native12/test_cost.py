"""Exercise the native price path and the six custom owner checks with a mock roster."""
from pathlib import Path
import sys,struct,csv
root=Path(__file__).resolve().parents[1]
stage=root/'deliver195/native12'
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
u.mem_map(0,0x2800000)
u.mem_write(0,(root/'deliver195/patch12/seg10').read_bytes())
def put(p,v):u.mem_write(p,struct.pack('<Q',v))
for file in ['relocations','extra-words']:
    with (stage/(file+'.csv')).open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['Module'].startswith('Mods/') and r['Word']:
                u.mem_write(int(r.get('New',r.get('Address')),16),struct.pack('<I',int(r['Word'],16)))
unit,person,mir=0x2300000,0x2310000,0x2320000
put(unit+0x188,person)
put(person+8,person+128)
put(mir+8,mir+128)
names=['マーズ','クレール','カーラ','ジュラ','スミルノス','アウロラ']
def intercept(u,pc,*args):
    if pc==0x1a72840: # imported strlen
        u.reg_write(UC_ARM64_REG_X0,bytes(u.mem_read(u.reg_read(UC_ARM64_REG_X0),128)).index(0))
        u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
    if pc==0x6ec5b0:
        u.reg_write(UC_ARM64_REG_X0,unit)
        u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,intercept)
for name in names:
    for match in (False,True):
        for cost in (100,101,0):
            u.mem_write(mir+128,('MIR_'+name).encode()+b'\0')
            u.mem_write(person+128,('PID_'+(name if match else 'missing')).encode()+b'\0')
            u.reg_write(UC_ARM64_REG_SP,0x2400000)
            u.reg_write(UC_ARM64_REG_X19,cost)
            u.reg_write(UC_ARM64_REG_X20,mir)
            try:u.emu_start(0x91260c,0x9126b8,count=5000)
            except UcError:
                print(hex(u.reg_read(UC_ARM64_REG_PC)),hex(u.reg_read(UC_ARM64_REG_LR)))
                raise
            assert u.reg_read(UC_ARM64_REG_PC)==0x9126b8,hex(u.reg_read(UC_ARM64_REG_PC))
            assert u.reg_read(UC_ARM64_REG_SP)==0x2400000
            assert u.reg_read(UC_ARM64_REG_X19)==(cost//2 if match else cost),(name,match,cost)
print('36 blessing price checks passed')
