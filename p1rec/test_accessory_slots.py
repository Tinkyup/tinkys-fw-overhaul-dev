"""Offline regression for the six physical item slots. Requires Unicorn 2."""
from pathlib import Path
import sys

from unicorn import *
from unicorn.arm64_const import *
print('emulator',uc_version())
import struct
base=Path(__file__).resolve().parents[1]
emu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
emu.mem_map(0x100000,0x2400000)
emu.mem_map(0x3000000,0x400000)
wr=emu.mem_write
rd=lambda a,n:bytes(emu.mem_read(a,n))
def put(a,v,n=8):wr(a,v.to_bytes(n,'little'))
def get(a,n=8):return int.from_bytes(rd(a,n),'little')
def x(n,v=None):
 r=getattr(sys.modules['unicorn.arm64_const'],'UC_ARM64_REG_X'+str(n))
 if v is not None:emu.reg_write(r,v)
 return emu.reg_read(r)
m=(base/'exefs/main.mem').read_bytes()

wr(0x600000,m[0x600000:0x720000])
raw=next((base/'out143').glob('*/Mods/exefs/*.ips')).read_bytes()
i=5
while raw[i:i+4]!=b'EEOF':
 a,n=struct.unpack_from('>IH',raw,i);i+=6
 assert n
 wr(a-256,raw[i:i+n]);i+=n

unit=0x3000000
inv=unit+0x33c
table=0x3100000
vec=table+0x100
put(0x216a8b8,0x22099f8)
put(0x22099f8,table)
put(table+64,vec)
for i,use in enumerate([0,26,26,27,27,28,28,29,29,3,4],0):
 a=vec+0x1000+512*i
 put(vec+i*8,a)
 put(a+72,13 if 1<=i<=8 else 2,1)
 put(a+73,use,1)
put(0x715344,0xd503201f,4)
put(0x7154e4,0xd65f03c0,4)
def setup(items):
 wr(inv,bytes(240))
 for i,item in enumerate(items):put(inv+i*8,item|0x4000000)
 emu.reg_write(UC_ARM64_REG_SP,0x3300000)
def flags():
 return [i for i in range(30) if get(inv+i*8+3,1)&1]
def equip(i):
 x(0,inv);x(1,i);x(30,0x180000)
 emu.emu_start(0x715340,0x180000,count=3000)
 assert emu.reg_read(UC_ARM64_REG_PC)==0x180000
for a in range(1,11):
 for b in range(1,11):
  setup([a,b]);equip(0);equip(1)
  assert flags()==([1] if max(a,b)<=2 or min(a,b)>=9 else [0,1]),(a,b,flags())
  equip(1);assert x(0)==0
  assert all(get(inv+8*i+3,1)&4 for i in range(2))
print('100 ordered pairs OK')
for i in range(6):
 for j in range(6):
  if i==j: continue
  items=[7,7,8,3,4,5]
  items[i]=1
  items[j]=2
  setup(items)
  for k in range(6):
   if k!=j:equip(k)
  equip(j)
  assert flags()==[k for k in range(6) if k!=i], flags()
print('30 shield placements OK')
# automatic pass after callbacks. Stub eligibility (reject slot 6) and refresh.
put(0x6ea680,0xd65f03c0,4)
put(0x81f860,0xd65f03c0,4)
def eligible(u,a,n,d):x(0,int(x(0)!=inv+32))
emu.hook_add(UC_HOOK_CODE,eligible,begin=0x6ea680,end=0x6ea680)
for shield in (None,0,1):
 setup([1,2,7,8,5,8])
 if shield!=None:equip(shield)
 put(unit+0x1a0,1<<28,4)
 x(19,unit);x(20,inv)
 emu.emu_start(0x6df89c,0x6df974,count=10000)
 assert emu.reg_read(UC_ARM64_REG_PC)==0x6df974
 assert flags()==[shield or 0,2,3,5],flags()
print('auto equip OK')

# Check every ordered pair of the shipped accessories, including duplicates.
sys.path.insert(0, str(base/'work72'))
from sk import SK
items = SK(str(next((base/'out143').glob('*/Mods/romfs/GameData/Item.bin'))))
uses = [items.get(k,5) for k in items.rows if items.get(k,4)==13]
assert set(uses)=={26,27,28,29}
for i,use in enumerate(uses,1):
    row = vec+0x1000+512*i
    put(vec+i*8,row)
    put(row+72,13,1)
    put(row+73,use,1)
for i,a in enumerate(uses,1):
    for j,b in enumerate(uses,1):
        setup([i,j])
        equip(0)
        equip(1)
        assert (get(inv+3,1),get(inv+11,1)) == (4 if a==b==26 else 5,5),(i,j)
print(len(uses)**2,'Item.bin pairs OK')
