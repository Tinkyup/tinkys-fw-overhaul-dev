"""Blessing for the six 1.2 MIR entries with a PID and full-screen effect."""
names=['マーズ','クレール','カーラ','ジュラ','スミルノス','アウロラ']
cmd='SID_FW_Blessing'
var='FW_BlessingMap'
def data(s,t,regular,out,stage,save):
 from sk import SK,cell,key
 from transplant import Merger
 from preview12_layout import msbtx,write,v,p
 import struct
 i=next(i for i in s.S.inst if i['name']=='加護')
 ty=s.S.types[i['type']]
 for j,name in enumerate(names,2):
  o=i['rows']+j*ty['rs']
  assert key(s.K,o)=='MIR_'+name and cell(s.K,o,ty['fields'][8]).startswith('UI_Deco_GodSkill_')
  pid='PID_'+name
  t.strs(pid,13,t.get(pid,13)+[cmd])
 s.clone('SID_FW_集中',cmd)
 s.strs(cmd,120,[])
 for j in (141,144,147,148,151):s.K.ptr.pop(s.o(cmd)+s.F[j][3],None);struct.pack_into('<Q',s.K.data,s.o(cmd)+s.F[j][3],0)
 for j,k in [(0,'MSID_FW_Blessing'),(2,'MSID_H_FW_Blessing'),(5,'MID_BtlMenu_Skill_Blessing'),(154,'IconSkill_SID_女神の結界')]:s.sptr(cmd,j,k)
 s.num(cmd,140,1)
 vfile=regular/'GameData/Variable.bin';a=SK(vfile);b=SK(vfile)
 r,=[o for o in (b.i['rows']+j*b.t['rs'] for j in range(b.i['count'])) if cell(b.K,o,b.F[0])=='FW_マーズ竜化済']
 dest,=Merger(a.K,b.K).insert_rows(a.i['name'],None,[r],a.t['rs'])
 a.K.set_ptr(dest+a.F[0][3],('s',var))
 struct.pack_into('<i',a.K.data,dest+a.F[3][3],0xffff)
 a=save(a,'Variable')
 assert cell(a.K,dest,a.F[0])==var
 for f in p.glob('Msg/*/System_Bmap.msbt.zst'):
  rel=f.relative_to(p)
  if f.parent.name=='EUen':continue
  m,_=msbtx.load(str(regular/rel if (regular/rel).exists() else v/rel))
  n,_=msbtx.load(str(f.with_name('System.msbt.zst')))
  label,helptext=text(f.parent.name,n)
  m.add('MID_BtlMenu_Skill_Blessing',label,next(iter(m.labels)))
  write(out/rel,m.encode())
 stage('Msg/EUen/System_Bmap.msbt.zst',(out/'Msg/USen/System_Bmap.msbt.zst').read_bytes())
def text(lang,n):
 if lang.endswith('en'):return b'Blessing\0',b"Invoke this unit's blessing once per map.\nCannot be combined with an active blessing.\0"
 if lang=='CNzh':return '加护\0'.encode(),'发动自身的加护。每张地图限用一次。\n无法与生效中的加护叠加。\0'.encode()
 if lang=='TWzh':return '加護\0'.encode(),'發動自身的加護。每張地圖限用一次。\n無法與生效中的加護重複。\0'.encode()
 for key in ['MID_SysMenu_Miracle','MID_KeyHelp_Miracle','MID_TempleMenu_MiracleEquip']:
  if key in n.labels:
   t=n.texts[n.labels[key]]
   return t,t
 raise ValueError(lang)

def install(L,lines,entry,word,hooks,b,fnv,mov64):
 # Resolve the selected unit and MIR by key, never the displayed menu ordinal.
 c=entry(0x1a33b80,'add x0,sp,#8','blessEnable')+lines('stp x8,x9,[sp,#-16]!;mov x0,x19;bl {isBless};ldp x8,x9,[sp],#16;cbnz w0,{enableOnly};add x0,sp,#8;b @0x1a33b84')
 c+=[L('enableOnly')]+lines('bl {eligible};cmp x0,#0;cset w0,ne;b @0x1a33b8c')
 c+=entry(0x1a336c8,'ldr x8,[x19]','blessPress')+lines('mov x0,x19;bl {isBless};cbnz w0,{cast};ldr x8,[x19];b @0x1a336cc')
 # Callback at 1890ed0 consumes only closure->item (+8) and item->miracle
 # (+60). It schedules map action 0xf, choosing the original human proc label.
 # Each dispatch defaults to paid, even after an interrupted free action.
 # Only the god command arms a waiver after the native action is queued.
 c+=entry(0x1890ef4,'ldr x8,[x20]','paidDefault')+lines('bl {var};cbz x0,{queued};ldr w8,[x0,#0x20];and w8,w8,#0x3f;str w8,[x0,#0x20]')+[L('queued')]+lines('ldr x8,[x20];b @0x1890ef8')
 c+=[L('cast')]+lines('bl {eligible};cbz x0,{reject};sub sp,sp,#0x80;str w2,[sp];add x9,sp,#0x10;str x9,[sp,#8];str x0,[sp,#0x70];mov x0,sp;bl @0x1890ed0;bl {var};cbz x0,{finishCast};ldr w2,[sp];ldr w8,[x0,#0x20];orr w8,w8,w2;orr w8,w8,#0x100;str w8,[x0,#0x20]')+[L('finishCast')]+lines('add sp,sp,#0x80;mov w0,#2;b @0x1a3376c')+[L('reject'),'b @0x1a33768']
 c+=[L('isBless')]+lines('ldr w8,[x0,#0x54];and x8,x8,#0x7fff;adrp x9,0x216a000;ldr x9,[x9,#0x8c0];ldr x9,[x9];ldr x9,[x9,#0x40];ldr x8,[x9,x8,lsl #3];cbz x8,{nobless};ldr x0,[x8,#8];cbz x0,{nobless};stp x29,x30,[sp,#-16]!;bl @0x7ac700;ldp x29,x30,[sp],#16')+mov64(9,fnv(cmd))+lines('cmp x0,x9;cset w0,eq;ret')+[L('nobless'),'mov w0,wzr','ret']
 c+=[L('var')]+lines('stp x29,x30,[sp,#-32]!;adrp x0,0x220a000;ldr x0,[x0,#0xb10];cbz x0,{vret};ldr x0,[x0,#0x30];cbz x0,{vret}')+mov64(8,fnv(var))+lines('str x8,[sp,#16];add x1,sp,#16;bl @0x65cd00')+[L('vret'),'ldp x29,x30,[sp],#32','ret']
 c+=[L('eligible')]+lines('stp x29,x30,[sp,#-64]!;stp x19,x20,[sp,#16];stp x21,x22,[sp,#32];adrp x8,0x216a000;ldr x8,[x8,#0xed0];ldr x8,[x8];cbz x8,{no};ldrsb w8,[x8,#0x1c];cmp w8,#0;b.ge {no};bl @0x1a2ec50;cbz x0,{no};ldr x8,[x0,#0x1b8];cbz x8,{no};ldrb w8,[x8,#0x10];cbnz w8,{no};ldr x8,[x0,#0x188];cbz x8,{no};ldr x0,[x8,#8];bl @0x7ac700')
 for i,n in enumerate(names):
  c+=mov64(8,fnv('PID_'+n))+['cmp x0,x8',f'b.ne {{not{i}}}',f'mov w21,#{1<<i}']+mov64(22,fnv('MIR_'+n))+['b {find}',L('not'+str(i))]
 c+=['b {no}',L('find')]+lines('bl {var};cbz x0,{no};ldr w9,[x0,#0x20];tst w9,w21;b.ne {no};mov x20,x0;adrp x8,0x220a000;ldr x8,[x8,#0xb10];ldr x8,[x8,#0xa0];cbz x8,{no};ldp x19,x9,[x8,#8];str x9,[sp,#48]')+[L('search')]+lines('ldr x9,[sp,#48];cmp x19,x9;b.hs {no};ldr x8,[x19,#16];cbz x8,{advance};ldr x0,[x8,#8];cbz x0,{advance};bl @0x7ac700;cmp x0,x22;b.eq {found}')+[L('advance'),'add x19,x19,#32','b {search}',L('found')]+lines('mov x0,x19;mov x1,x20;mov w2,w21;b {eret}')+[L('no'),'mov x0,xzr',L('eret')]+lines('ldp x21,x22,[sp,#32];ldp x19,x20,[sp,#16];ldp x29,x30,[sp],#64;ret')
 # Clear only on fresh deployment. The resume branch skips the placement call.
 # Leave the phase hook to Beckon and never refresh uses on a turn boundary.
 assert word(0x727660)==b(0x727660,0x73df60,True)
 hooks[0x727660]='blessReset'
 c+=[L('blessReset')]+lines('bl @0x73df60;bl {var};cbz x0,{resetdone};str wzr,[x0,#0x20]')+[L('resetdone'),'b @0x727664']
 assert word(0x763c08)==b(0x763c08,0x918a60,True)
 hooks[0x763c08]='blessSpend'
 c+=[L('blessSpend')]+lines('bl {var};cbz x0,{normalcost};ldr w8,[x0,#0x20];tst w8,#0x100;b.eq {normalcost};and w8,w8,#0xff;str w8,[x0,#0x20];b @0x763c0c')+[L('normalcost')]+lines('ldr x8,[x23,#0xb10];ldr x0,[x8,#0xa0];mov x1,x19;bl @0x918a60;b @0x763c0c')
 # Shared 1.2 cost logic, applied after any existing modifiers.
 for a,reg,back in [(0x917bd0,1,0x917c20),(0x918a9c,1,0x918b34),(0x918adc,1,0x918b5c),(0x188fc7c,21,0x188fcd4),(0x188fd3c,1,0x188fd88),(0x1491538,19,0x1491590)]:
  assert word(a)==b(a,0x9ec820,True)
  label='cost%x'%a;hooks[a]=label
  c+=[L(label),'bl {discount}',f'mov w{reg},w0',f'b @{back:#x}']
 c+=[L('discount')]+lines('stp x29,x30,[sp,#-64]!;stp x19,x20,[sp,#16];mov x19,x0;bl @0x9ec820;adrp x8,0x220a000;ldr x8,[x8,#0xb10];mov w9,#0x58;cbz x8,{getcost};ldrb w8,[x8,#13];cmp w8,#2;mov w9,#1;csel w8,w9,w8,hi;lsl w9,w8,#1;add w9,w9,#0x58')+[L('getcost')]+lines('ldrh w20,[x19,x9];tst w0,#255;b.eq {basecost};mov w1,w20;bl @0x9ec440;mov w20,w0')+[L('basecost')]+lines('ldr x0,[x19,#8];cbz x0,{costret};bl @0x7ac700')
 for name in names:
  c+=mov64(8,fnv('MIR_'+name))+['cmp x0,x8']+mov64(9,fnv('PID_'+name))+['b.eq {recruited}']
 c+=['b {costret}',L('recruited')]+lines('str x9,[sp,#32];mov w8,#1;str w8,[sp,#40];add x0,sp,#40;bl @0x6ec490')+[L('member')]+lines('cbz x0,{costret};ldr x8,[x0,#0x188];ldr x9,[x0,#0x1b0];str x9,[sp,#48];cbz x8,{nextmember};ldr x0,[x8,#8];bl @0x7ac700;ldr x9,[sp,#32];cmp x0,x9;b.eq {half}')+[L('nextmember'),'ldr x0,[sp,#48]','b {member}',L('half')]+lines('lsr w20,w20,#1')+[L('costret')]+lines('mov w0,w20;ldp x19,x20,[sp,#16];ldp x29,x30,[sp],#64;ret')
 return c
