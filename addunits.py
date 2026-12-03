import sys,struct,json,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); J=json.load(open(R+'job_ids.json',encoding='utf8')); FL=json.load(open(R+'flag_names.json',encoding='utf8'))
pid={v['pid'][4:]:int(k,16) for k,v in U.items() if v.get('kind')=='char'}
flag={v['name']:int(k,16) for k,v in FL.items()}
job={v['en']:int(k,16) for k,v in J.items() if v['en']}
keys=list(J); PLAY=[int(k,16) for k in keys[keys.index('95a9c7ea'):keys.index('680b2b65')+1] if '下馬' not in J[k]['jp']]
NC=0xf55f5af3
NEW=[('アスワン','Soldier'),('アレキサンドラ','Wing Soldier'),('イニオニ','Hunter'),('ウルタンド','Gladiator'),('ウーシュラ','Soldier'),
     ('キリーク','Soldier'),('キロイカ','Gladiator'),('クラプカ','Soldier'),('コウカ','Diviner'),('ジャスミン','Soldier'),
     ('セントリオン','Soldier'),('タホウニア','Soldier'),('ティアラ','Soldier'),('ディエゴ','Soldier'),('トロイア','Gladiator'),
     ('ヌッツォ','Hunter'),('ネイサン','Gladiator'),('バッカニア','Soldier'),('ベンディッツ','Hunter'),('ペペ','Hunter')]
raw=open('in/Auto','rb').read(); p=bytearray(core.unpack(raw))
MAS=[(i,2560) for i in range(13)]
for name,cls in NEW:
    f=core.SaveFile(p)
    assert pid[name] not in {x.person for x in f.units()}
    tpl=[x for x in f.units() if x.person==0x577e717e or U['%08x'%x.person]['name']=='Maxim'][-1]
    assert U['%08x'%tpl.person]['name']=='Maxim'
    k=job[cls]
    p=bytearray(core.new_unit(f,tpl,pid[name],k,1,30,(),MAS))
    f=core.SaveFile(p); u=f.units()[-1]
    p=bytearray(core.with_lists(f,u,MAS,[(c,254,4) for c in PLAY]+[(NC,254,4)]))
    for i in range(6):
        f=core.SaveFile(p); u=f.units()[-1]
        if i<len(u.skill_lists) and u.skill_lists[i]:
            p=bytearray(core.with_skill_list(f,u,i+1,[]))
    f=core.SaveFile(p); u=f.units()[-1]
    g=core.gear(f,u); assert g and g.ride is None and g.legion is None, name
    t=core.tail_at(p,u.start,u.end); p[t-9]=0
    assert (u.person==pid[name] and u.klass==k and not u.items and not any(u.skill_lists)), (hex(u.person),hex(u.klass),hex(k),u.items,[len(l) for l in u.skill_lists])
    # recruited + met flags, map 0
    for pre in ('加入_','面識_'):
        h=flag[pre+name]; f=core.SaveFile(p); m=core.flag_maps(f)[0]
        cur=[x for x in m.flags if x.hash==h]
        if not cur: p=bytearray(core.flag_add(f,m,h,1))
        else: assert cur[0].value==1
    print('added',U['%08x'%pid[name]]['name'],cls)
open('newpayload.bin','wb').write(p)
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104)
struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p)))
struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto','wb').write(out)
