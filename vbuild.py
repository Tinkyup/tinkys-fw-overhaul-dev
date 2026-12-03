import sys,re,struct,json,zstandard; sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude')
from dump import load,key,cell
from isfile import IsFile
import msbtx
MODG="/home/claude/out_mod/My Fortune's Weave Mod/romfs/"
V='/home/claude/gd/x/GameData/'
OUT='/home/claude/vanilla/romfs/GameData/'
def rows_of(path):
    f,sc=load(path); i=sc.inst[0]; t=sc.types[i['type']]
    return f,t,{key(f,i['rows']+t['rs']*r):i['rows']+t['rs']*r for r in range(i['count'])}
# ---------- Skill.bin: transplant my trigger/difficulty edits from mod-based final onto vanilla
fo,t,ro=rows_of(MODG+'GameData/Skill.bin')          # mod original
fh,_,rh=rows_of('/home/claude/hard/romfs/GameData/Skill.bin')   # final mod-based
raw=open(V+'Skill.bin','rb').read(); F=IsFile(raw); assert F.encode()==raw
fv,tv,rv=rows_of(V+'Skill.bin'); assert tv['rs']==t['rs']
FL=t['fields']; X={x[3]:x for x in FL}; argoff=[x for x in FL if x[0]=='引数0'][0][3]
COND=[118,120,122,124,126,128,130,132]; FLOATS=list(range(348,452,4))
log=[]
def set_args(o,vals):
    at=F.append(bytes(8*len(vals)))
    for j,v in enumerate(vals): F.set_ptr(at+8*j,('s',v))
    struct.pack_into('<HH',F.data,o+argoff,len(vals),8); F.set_ptr(o+argoff+8,('d',at))
for k,oh in rh.items():
    oo=ro.get(k)
    if oo is None: continue
    ch_c=[a for a in COND if cell(fo,oo,X[a])!=cell(fh,oh,X[a])]
    ch_f=[a for a in FLOATS if a in X and fo.data[oo+a:oo+a+4]!=fh.data[oh+a:oh+a+4]]
    ao=cell(fo,oo,FL[3]) or []; ah=cell(fh,oh,FL[3]) or []
    if not (ch_c or ch_f or ao!=ah): continue
    assert k in rv,('missing in vanilla',k)
    ov=rv[k]
    for a in ch_c:
        assert cell(fv,ov,X[a])==cell(fo,oo,X[a]),(k,a,cell(fv,ov,X[a]),cell(fo,oo,X[a]))
        struct.pack_into('<h',F.data,ov+a,cell(fh,oh,X[a]))
    for a in ch_f:
        assert fv.data[ov+a:ov+a+4]==fo.data[oo+a:oo+a+4]
        F.data[ov+a:ov+a+4]=fh.data[oh+a:oh+a+4]
    if ao!=ah:
        av=cell(fv,ov,FL[3]) or []; assert av==ao,(k,av,ao)
        set_args(ov,ah)
    log.append((k,len(ch_c),len(ch_f),ao!=ah))
# descriptions that were done in text files: put them in the row's own values instead
def msg(p): 
    m=msbtx.Msbt(zstandard.ZstdDecompressor().decompress(open(p,'rb').read(),max_output_size=1<<26)); return {l:m.texts[i] for l,i in m.labels.items()}
TS=msg(MODG+'Msg/USen/Skill.msbt.zst'); TI=msg(MODG+'Msg/USen/Item.msbt.zst')
TAG=re.compile(rb'rigger % = \x0e\x01\x00(.)\x00\x00\x00',re.S)
SKW={'SID_業師':'Dex','SID_奇跡の宝珠効果':'Lck ÷ 2','SID_風来の宝珠効果':'Spd','SID_追撃の宝珠効果':'Str','SID_絶風の宝珠効果':'Spd','SID_迅雷の宝珠効果':'Str',
     'SID_粒子錬紋効果':'Mag','SID_轟炎の宝珠効果':'Dex','SID_翠嵐の宝珠効果':'Spd','SID_魔毒の骨鎖効果':'Mag'}
fv2,_=load(V+'Skill.bin')
for k,w in SKW.items():
    ov=rv[k]; lab=cell(fv2,ov,FL[2]); mm=TAG.search(TS.get(lab,b''))
    assert mm,(k,lab); idx=mm.group(1)[0]
    vals=list(cell(fv2,ov,FL[3]) or [])
    # args may have been replaced already above (not for these); extend if needed
    assert idx<len(vals),(k,idx,vals)
    old=vals[idx]; vals[idx]=w; set_args(ov,vals); log.append((k,'desc',old,w))
open(OUT+'Skill.bin','wb').write(F.encode())
json.dump(log,open('/home/claude/vanilla/skill_log.json','w'),ensure_ascii=False)
print('Skill rows edited',len(log))
# ---------- Item.bin: accessory descriptions via item values
ITW={'MIID_H_MiracleJewel':'Lck ÷ 2','MIID_H_FuraiJewel':'Spd','MIID_H_PursuitJewel':'Str','MIID_H_SeverJewel':'Spd','MIID_H_LightningJewel':'Str',
     'MIID_H_ParticleEmblem':'Mag','MIID_H_FlameJewel':'Dex','MIID_H_StormJewel':'Spd','MIID_H_PoisonBone':'Mag'}
raw=open(V+'Item.bin','rb').read(); G=IsFile(raw); assert G.encode()==raw
fi,ti,ri=rows_of(V+'Item.bin'); IF={}
for x in ti['fields']: IF.setdefault(x[0],x)
ia=IF['引数0'][3]; done=[]
for k,o in ri.items():
    lab=cell(fi,o,IF['ヘルプ'])
    if lab in ITW:
        mm=TAG.search(TI[lab]); assert mm,(lab,TI[lab]); idx=mm.group(1)[0]
        vals=list(cell(fi,o,IF['引数0']) or []); assert idx<len(vals),(k,vals)
        old=vals[idx]; vals[idx]=ITW[lab]
        at=G.append(bytes(8*len(vals)))
        for j,v in enumerate(vals): G.set_ptr(at+8*j,('s',v))
        struct.pack_into('<HH',G.data,o+ia,len(vals),8); G.set_ptr(o+ia+8,('d',at)); done.append((k,lab,old,ITW[lab]))
open(OUT+'Item.bin','wb').write(G.encode()); print('Item rows edited',len(done)); [print('  ',d) for d in done]
