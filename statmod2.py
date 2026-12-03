import sys,re,struct,json,zstandard,os; sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from flatscan import *
from isfile import IsFile
import msbtx
CODE={'Str':1001,'Mag':1002,'Dex':1003,'Spd':1004,'Lck':1005,'Def':1006,'Res':1007,'Cha':1008}
rep=json.load(open('/home/claude/statmod/report.json'))
plan=rep['plan']; targets={}
for name,stat,x2,k,old in rep['report']: targets.setdefault(name,[]).append(k)
LCK2={'Miracle Gem','Evasion'}|{n for n,c,s,x in plan if c=='Divine diadem'}
FLAT={n for n,c,s,x in plan if x}|{'Spirit Gem'}
raw=open('/home/claude/mk/romfs/GameData/Skill.bin','rb').read(); F=IsFile(raw)
assert F.encode()==raw
skrow={key(fs_,si['rows']+st['rs']*r):si['rows']+st['rs']*r for r in range(si['count'])}
def roll_slot(o):
    for a in (120,128):
        if cell(fs_,o,sidx[a])==1016 and cell(fs_,o,sidx[a+2])==5 and 0<cell(fs_,o,sidx[a+4])<1000: return a
disp=lambda k:S[k]['name'].rstrip('?').strip()
setting={}   # row key -> (a1,code,label)
summary=[]
for name,cat,stat,x2 in plan:
    if name in FLAT: summary.append((name,'flat (unchanged)')); continue
    nm=name.rstrip('+') if name=="Redblade's Will+" else name
    ks=sorted(set(targets[name]))
    if name=='Poisonbone Chain': continue
    if name in LCK2:
        for k in ks: setting[k]=(1017,1005,'Lck ÷ 2')
        summary.append((name,'Lck ÷ 2 (all)')); continue
    has_plus=any('＋' in k for k in ks) and any('＋' not in k for k in ks)
    for k in ks:
        if has_plus and '＋' not in k: setting[k]=(1017,CODE[stat],stat+' ÷ 2')
        else: setting[k]=(1016,CODE[stat],stat)
    summary.append((name,(stat+' ÷ 2 / + '+stat) if has_plus else stat))
# SID_魂魄の天冠 is Duality, not Poisonbone; Poisonbone chain effect row stays flat
for k,(a1,code,lab) in setting.items():
    o=skrow[k]; a=roll_slot(o); assert a,k
    struct.pack_into('<h',F.data,o+a,a1); struct.pack_into('<h',F.data,o+a+4,code)
# descriptions: per-row trigger arg for skills (non-accessory); find trigger tag index from msbt
dec=zstandard.ZstdDecompressor().decompress(open('/home/claude/mk/romfs/Msg/USen/Skill.msbt.zst','rb').read(),max_output_size=1<<26)
M=msbtx.Msbt(dec)
TAGI=re.compile(rb'rigger % = \x0e\x01\x00(.)\x00\x00\x00',re.S)
argoff=[x for x in SF if x[0]=='引数0'][0][3]
desc_rows=[]; acc_labels={}
ACC={'Miracle Gem','Wander Gem','Scourge Gem','Nullwind Gem','Bolt Gem','Electron Agitator','Conflagrant Gem','Verdant Gem','Spirit Gem','Anguishing Shield','Poisonbone Chain','Laia'}
for name,cat,stat,x2 in plan:
    if name in FLAT: continue
    nm=name.rstrip('+') if name=="Redblade's Will+" else name
    if cat in('Accessory','Spell'):
        if name=='Laia': continue
        lab=next(cell(fs_,skrow[k],SF[2]) for k in targets[name])
        acc_labels[lab]=setting[targets[name][0]][2]; continue
    # display rows: named rows with that name that own help with a trigger tag
    named=[k for k in skrow if disp(k)==nm and cell(fs_,skrow[k],SF[2])]
    for k in named:
        o=skrow[k]; lab=cell(fs_,o,SF[2]); t=M.texts[M.labels[lab]] if lab in M.labels else b''
        mm=TAGI.search(t)
        if not mm: continue
        idx=mm.group(1)[0]
        # which value: row itself if it has a roll row setting, else its + / base counterpart
        kk=k
        if kk not in setting:
            cands=[x for x in setting if x in targets[name] and (('＋' in x)==('＋' in k))]
            kk=cands[0] if cands else None
        if not kk: continue
        word=setting[kk][2]
        cnt,es=struct.unpack_from("<HH",F.data,o+argoff)
        if idx>=cnt: continue
        base=F.target(o+argoff+8)[1]
        vals=[F.target(base+j*es)[1] for j in range(cnt)]
        assert es==8 and all(isinstance(v,str) for v in vals),(k,es,vals)
        old=vals[idx]; vals[idx]=word
        at=F.append(bytes(8*cnt))
        for j,v in enumerate(vals): F.set_ptr(at+j*8,('s',v))
        F.set_ptr(o+argoff+8,('d',at)); desc_rows.append((name,k,old,word))
open('/home/claude/statmod2/romfs/GameData/Skill.bin','wb').write(F.encode())
def patch(src,dst,lab2w):
    d=zstandard.ZstdDecompressor().decompress(open(src,'rb').read(),max_output_size=1<<26)
    m=msbtx.Msbt(d); Sx={n:b for n,b,p in m.secs}
    if m.atr: m._ob=8+struct.unpack_from('<I',Sx['ATR1'],0)[0]*struct.unpack_from('<I',Sx['ATR1'],4)[0]
    assert m.encode()==d; done=[]
    R=re.compile(rb'(rigger % = )(?:\x0e\x01\x00.\x00\x00\x00|\d+)',re.S)
    for lab,w in lab2w.items():
        if lab in m.labels:
            i=m.labels[lab]; n,c=R.subn(lambda mm:mm.group(1)+w.encode(),m.texts[i])
            if c: m.texts[i]=n; done.append(lab)
    open(dst,'wb').write(zstandard.ZstdCompressor(level=19).compress(m.encode())); return done
item_map={}
for kk,v in I.items():
    if v['name'] in ACC and v['name'] not in FLAT and v['name']!='Laia' and v['name'] in targets:
        h=cell(fi,ii['rows']+it['rs']*list(I).index(kk),IF['ヘルプ'])
        n=v['name']; ks=targets[n]; item_map[h]=setting[[k for k in ks if k in setting][0]][2]
res={}
for lang in ('USen','EUen'):
    res[lang]=patch('/home/claude/mk/romfs/Msg/%s/Skill.msbt.zst'%lang,'/home/claude/statmod2/romfs/Msg/%s/Skill.msbt.zst'%lang,acc_labels)
res['item']=patch(MOD+'Msg/USen/Item.msbt.zst','/home/claude/statmod2/romfs/Msg/USen/Item.msbt.zst',item_map)
json.dump({'summary':summary,'setting':{k:v for k,v in setting.items()},'desc_rows':desc_rows,'res':res},open('/home/claude/statmod2/report.json','w'),ensure_ascii=False,indent=0)
