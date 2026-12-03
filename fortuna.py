import sys,struct,json,re,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude')
import fefw_core as core, fefw_save as fs
from wtype import iname
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); J=json.load(open(R+'job_ids.json',encoding='utf8')); S=json.load(open(R+'skill_ids.json',encoding='utf8')); I=json.load(open(R+'item_ids.json',encoding='utf8')); FL=json.load(open(R+'flag_names.json',encoding='utf8'))
irow={int(k,16):n for n,k in enumerate(I)}
flag={v['name']:int(k,16) for k,v in FL.items()}
keys=list(J); PLAY=[int(k,16) for k in keys[keys.index('95a9c7ea'):keys.index('680b2b65')+1] if '下馬' not in J[k]['jp']]
NC=0xf55f5af3; AVATAR=0x52d22499; FORTUNA=next(int(k,16) for k,v in U.items() if v['pid']=='PID_フォトナ')
assert AVATAR in PLAY
raw=open('in/Auto','rb').read(); p=bytearray(core.unpack(raw)); f=core.SaveFile(p); us=f.units()
assert FORTUNA not in {x.person for x in us}
# all combat arts: every art any unit can use or has equipped, plus every named art from the arts list
by_en={}
for k,v in S.items():
    if v['en']: by_en.setdefault(v['en'],int(k,16))
arts=[]
for x in us:
    for i in list(x.skill_lists[0])+list(x.skill_lists[3]):
        if i not in arts: arts.append(i)
for line in open('/home/claude/arts.csv',encoding='utf8'):
    n=line.split(',')[0].strip()
    if n and not n.startswith('#') and n in by_en and by_en[n] not in arts: arts.append(by_en[n])
# all spells any player unit carries
spells=[]
for x in us:
    for i in core.unit_items(f,x):
        if i.magic and i.id not in spells: spells.append(i.id)
spells.sort(key=lambda h:irow[h])
sn=lambda i:(S.get('%08x'%i,{}).get('en') or S.get('%08x'%i,{}).get('jp'))
tpl=[x for x in us if U['%08x'%x.person]['name']=='Mars'][0]
MAS=[(i,2560) for i in range(13)]
p=bytearray(core.new_unit(f,tpl,FORTUNA,AVATAR,1,30,(),MAS))
def last():
    ff=core.SaveFile(p); return ff,ff.units()[-1]
f,u=last(); p=bytearray(core.with_lists(f,u,MAS,[(c,254,4) for c in PLAY]+[(NC,254,4)]))
for i in range(6):
    f,u=last()
    if u.skill_lists[i]: p=bytearray(core.with_skill_list(f,u,i+1,[]))
f,u=last(); g=core.gear(f,u); assert g is None or (g.ride is None and g.legion is None)
t=core.tail_at(p,u.start,u.end); p[t-9]=0
f,u=last(); p=bytearray(core.with_skill_list(f,u,6,arts))
f,u=last(); p=bytearray(core.with_skill_list(f,u,4,arts))
want=['Draw Back','Swap','Resist Stance']
eq=[by_en[n] for n in want if n in by_en and by_en[n] in arts]
for i in arts:
    if len(eq)>=5: break
    if sn(i) in ('魔法指揮＋＋','防衛指揮＋＋') and i not in eq: eq.append(i)
f,u=last(); p=bytearray(core.with_skill_list(f,u,1,eq))
first_attack=next(h for h in spells if I['%08x'%h]['en']=='Excalibur')
items=[]
for h in spells:
    ex=struct.pack('<HBBB3x',irow[h],0,1,2) if h==first_attack else b''
    items.append(core.Item(h,ex,True))
f,u=last(); p=bytearray(core.with_items(f,u,items))
for pre in ('加入_','面識_'):
    h=flag[pre+'フォトナ']; f=core.SaveFile(p); m=core.flag_maps(f)[0]
    cur=[x for x in m.flags if x.hash==h]
    if not cur: p=bytearray(core.flag_add(f,m,h,1))
    else: assert cur[0].value==1
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104); struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p))); struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto','wb').write(out)
json.dump({'arts':[sn(i) for i in arts],'eq':[sn(i) for i in eq],'spells':[I['%08x'%h]['en'] for h in spells]},open('fortuna.json','w'),ensure_ascii=False)
print('arts',len(arts),'equipped',[sn(i) for i in eq],'spells',len(spells))
