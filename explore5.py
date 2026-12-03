import sys,struct,json,re
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); J=json.load(open(R+'job_ids.json',encoding='utf8')); FL=json.load(open(R+'flag_names.json',encoding='utf8'))
nm=lambda h:U.get('%08x'%h,{}).get('name','%08x'%h)
rec={v['name'][3:]:int(k,16) for k,v in FL.items() if re.fullmatch(r'加入_[^A-Za-z0-9_]+',v['name'])}
pid={v['pid'][4:]:int(k,16) for k,v in U.items() if v.get('kind')=='char'}
print('recruit flags',len(rec),'without PID:',[n for n in rec if n not in pid])
raw=open('in/Auto','rb').read(); p=bytearray(core.unpack(raw)); f=core.SaveFile(p)
have={x.person for x in f.units()}
roster={n:pid[n] for n in rec if n in pid}
missing={n:h for n,h in roster.items() if h not in have}
print('in save not on recruit list:',[nm(h) for h in have if h not in roster.values()])
print('missing',len(missing),[(n,nm(h)) for n,h in missing.items()])
# embedded saves
m=struct.pack('<I',core.MAGIC); i=p.find(m); emb=[]
while i>=0:
    size=struct.unpack_from('<I',p,i+4)[0]
    if struct.unpack_from('<I',p,i+12)[0]==1 and size>0x1000: emb.append((i,size))
    i=p.find(m,i+4)
for at,size in emb:
    body=bytearray(p[at+32:at+32+size])
    try:
        ef=core.SaveFile(body); eu=ef.units()
        print('embedded',hex(at),hex(size),'units',len(eu),'has missing:',[nm(x.person) for x in eu if x.person in missing.values()])
    except Exception as e: print('embedded',hex(at),'ERR',repr(e)[:100])
