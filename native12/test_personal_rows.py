from test_level import *
import registry
gd=dest/'Mods/romfs/GameData'
page,slots,vector,table,db=0x2410000,0x2420000,0x2430000,0x2440000,0x2500000
put(page+0x448,unit);put(page+0x530,slots)
put(slots+0x48,slots+256);put(slots+0x50,slots+512)
put(0x21b0610,table-32);put(0x21b05e8,table-24);put(table-24,table-128);put(table-64,table)
put(unit+0x720,1024);put(unit+0x6f0,vector)
def skip(u,pc,*args):
 if pc in (0x16567e0,0x1656b30):
  u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,skip)
from personal_rows import pairs
people=SK(gd/'Person_P2.bin')
prestige='SID_FW_P_神秘の加護'
def run(grants,expected):
 for i,k in enumerate(grants):
  ptr=db+i*2048
  record=skills[k]
  u.mem_write(ptr,record)
  put(ptr+24,ptr)
  put(ptr+32,0 if k=='empty' else ptr+1024)
  put(table+8*(5000+i),ptr)
  u.mem_write(vector+4*i,struct.pack('<I',0x20408000+5000+i))
 put(unit+0x6f8,vector+len(grants)*4)
 setr(27,page)
 u.reg_write(UC_ARM64_REG_SP,0x2400000)
 u.emu_start(0x165da0c,0x165da10,count=10000)
 assert u.reg_read(UC_ARM64_REG_PC)==0x165da10
 actual=[int.from_bytes(u.mem_read(slots+256*j+60,4),'little') for j in range(3)]
 assert actual==[0x20408000+5000+grants.index(k) for k in expected],(expected,actual)
skills={}
for n in ['Skill','Skill_P2']:
 f=IsFile((gd/(n+'.bin')).read_bytes())
 size=sheet(f,0)[1]['rs']
 for k,o in registry.index(f).items():
  skills[k]=bytes(f.data[o:o+size])
 skills['empty']=skills[prestige]
 for pid,(sid,who) in zip(['PID_アウロラ','PID_ジュラ','PID_スミルノス'],pairs):
  grants=[s for s in people.get(pid,13) if s in skills]
  joined='SID_'+sid
  aura='SID_[e]FW_disp_'+who
  for order in (grants,grants[::-1]):
   for extra in ([],['empty']):
    run([prestige]+extra+order,[prestige,joined,aura])
  run([prestige,aura,'SID_[e]FW_disp_Aurora_bond'],[prestige,aura,'SID_[e]FW_disp_Aurora_bond'])
print('30 personal status checks passed with high indices and packed handles')
