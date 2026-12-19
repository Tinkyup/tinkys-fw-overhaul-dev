"""Check the runtime tier walk and status selector with both 1.2 skill layers."""
from test_level import *
from registry import ids
from skill_family import FAMILY,famkey
gd=dest/'Mods/romfs/GameData'
s=SK(gd/'Skill.bin')
p=SK(gd/'Skill_P2.bin')
catalog={}
for t in (s,p):
 for k,i in ids(t.K).items():
    assert i not in catalog
    catalog[i]=(t,k)
for layer in ['P0','P1']:
 rel='romfs/GameData/Skill_'+layer+'.bin'
 path=next(q/rel for q in (native,old,base) if (q/rel).exists())
 t=SK(path)
 for k,i in ids(t.K).items():
    assert i not in catalog
    catalog[i]=(t,k)
def get(i):return u.reg_read(UC_ARM64_REG_X0+i)
def run(pc,end):
 u.emu_start(pc,end,count=10000)
 assert u.reg_read(UC_ARM64_REG_PC)==end
page,slots,vector,table,db=0x2410000,0x2420000,0x2430000,0x2440000,0x2500000
put(page+0x448,unit);put(page+0x530,slots)
put(slots+0x48,slots+256);put(slots+0x50,slots+512)
put(0x21b0610,table-32);put(0x21b05e8,table-24);put(table-24,table-128);put(table-64,table)
put(unit+0x720,1024);put(unit+0x6f0,vector)
def skip(u,pc,*args):
 if pc in (0x16567e0,0x1656b30):
    u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,skip)
for i,(t,k) in catalog.items():
 ptr=db+i*2048
 o=t.o(k)
 u.mem_write(ptr,bytes(t.K.data[o:o+t.t['rs']]))
 put(ptr+24,ptr+904);put(ptr+32,ptr+960)
 put(table+8*i,ptr)
for mode in ('main','merged','overlay'):
 setr(24,255);setr(25,0);setr(26,0)
 groups={}
 active={}
 for i,(t,k) in sorted(catalog.items()):
    if mode=='main' and t is p or mode=='overlay' and t is s and k in p.rows:continue
    setr(19,table+8*i)
    run(0x6ff97c,0x6ff9cc)
    groups[i]=int.from_bytes(u.mem_read(db+i*2048+904+0x468,4),'little')
    active[k]=i
 for prestige,base in FAMILY.items():
    assert groups[active[prestige]]==groups[active[base]]!=0,(mode,prestige,base)
 for suffix,base,joined,who in [('神秘の加護','神秘の加護','神秘の加護（加入）','Aurora'),('大魔結界','大魔結界','魔術の神智','Smyrnos'),('氷鏡の加護','氷鏡の加護（ジュラ）','女神の結界','Jurah')]:
    prestige='SID_FW_P_'+suffix
    assert groups[active[prestige]]==groups[active['SID_'+base]]!=0
    assert groups[active[prestige]]!=groups[active['SID_'+joined]]
    aura='SID_[e]FW_disp_'+who
    expected=[prestige,'SID_'+joined,aura]
    for pair in ([prestige,'SID_'+base],['SID_'+base,prestige]):
        grants=pair+expected[1:]
        for j,k in enumerate(grants):u.mem_write(vector+4*j,struct.pack('<I',active[k]))
        put(unit+0x6f8,vector+len(grants)*4)
        setr(27,page);u.reg_write(UC_ARM64_REG_SP,0x2400000)
        run(0x165da0c,0x165da10)
        output=[int.from_bytes(u.mem_read(slots+256*j+60,4),'little') for j in range(3)]
        assert output==[active[k] for k in expected],(mode,who,output)
 from lyrah import strings,magic,heal
 assert s.get(heal,30)==[['SID_ナバテア竜','SID_撃破済み']]
 assert s.get(magic,8)==11 and s.get(magic,140)==32783
 assert all(s.get(k,8)==10 for k in strings)
 body='SID_神威の肉体'
 veil='SID_[e]FW_disp_Lyrah'
 for count in (1,2,3):
    for grants in ([body,veil,*strings[:count]],[*strings[:count],body,veil]):
        for j,k in enumerate(grants):u.mem_write(vector+4*j,struct.pack('<I',active[k]))
        put(unit+0x6f8,vector+len(grants)*4)
        setr(27,page);u.reg_write(UC_ARM64_REG_SP,0x2400000)
        run(0x165da0c,0x165da10)
        output=[int.from_bytes(u.mem_read(slots+256*j+60,4),'little') for j in range(3)]
        assert output==[active[k] for k in (strings[count-1],body,veil)],(mode,count,output)
 print(mode,len(FAMILY),'Prestige pairs and 12 status selections passed')
