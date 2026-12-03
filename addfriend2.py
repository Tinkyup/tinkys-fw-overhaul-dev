import sys,struct,json,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); FL=json.load(open(R+'flag_names.json',encoding='utf8'))
flag={v['name']:int(k,16) for k,v in FL.items()}
NC=0xf55f5af3
raw=open('in/Auto_d','rb').read(); p=bytearray(core.unpack(raw))
mine=core.SaveFile(bytearray(core.unpack(open('/home/claude/work13/out/Auto','rb').read())))
have={x.person for x in core.SaveFile(p).units()}
todo=[x.person for x in mine.units() if x.person not in have]+[0x3f88145b,0xb8255a42]
for person in todo:
    f=core.SaveFile(p)
    tpl=[x for x in f.units() if U['%08x'%x.person]['name']=='Hong Hua'][0]
    p=bytearray(core.new_unit(f,tpl,person,NC,1,25,(),()))
    f=core.SaveFile(p); u=f.units()[-1]
    p=bytearray(core.with_lists(f,u,[],[(NC,0,0)]))
    for i in range(6):
        f=core.SaveFile(p); u=f.units()[-1]
        if u.skill_lists[i]: p=bytearray(core.with_skill_list(f,u,i+1,[]))
    f=core.SaveFile(p); u=f.units()[-1]
    g=core.gear(f,u); assert g is None or (g.ride is None and g.legion is None)
    t=core.tail_at(p,u.start,u.end); p[t-9]=0
    assert u.person==person and u.klass==NC and not u.items and not any(u.skill_lists)
    pid=U['%08x'%person]['pid'][4:]
    for pre in ('加入_','面識_'):
        h=flag[pre+pid]; f=core.SaveFile(p); m=core.flag_maps(f)[0]
        cur=[x for x in m.flags if x.hash==h]
        if not cur: p=bytearray(core.flag_add(f,m,h,1))
        elif cur[0].value!=1: raise SystemExit('flag set to other value '+pre+pid)
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104); struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p))); struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto_d','wb').write(out)
print('added',len(todo))
