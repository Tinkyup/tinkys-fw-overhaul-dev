import sys,csv,struct,re,zstandard; sys.path.insert(0,'/home/claude')
from flatscan import *
import msbtx,os
CODE={'Str':1001,'Mag':1002,'Dex':1003,'Spd':1004,'Lck':1005,'Def':1006,'Res':1007,'Cha':1008}
rows=list(csv.reader(open('/mnt/user-data/uploads/844eefcc-Fortunes_Weave___Flat-Trigger_Skills_-_Flat_triggers.csv',encoding='utf-8-sig')))
hdr=rows[0]; plan=[]
for r in rows[1:]:
    if len(r)<5 or not r[4].strip(): continue
    m=re.match(r'\s*(Str|Mag|Dex|Spd|Lck|Def|Res|Cha)\s*(\*\s*2)?\s*$',r[4]); assert m,r
    plan.append((r[0].strip(),r[1],m.group(1),bool(m.group(2))))
# skill rows with flat roll
roll_rows=[]
for r in range(si['count']):
    o=si['rows']+st['rs']*r; k=key(fs_,o)
    for a in (120,128):
        a1,c,a2=cell(fs_,o,sidx[a]),cell(fs_,o,sidx[a+2]),cell(fs_,o,sidx[a+4])
        if a1==1016 and c==5 and 0<a2<1000 and '非表示' not in k: roll_rows.append((k,o,a))
def disp(k): return S[k]['name'].rstrip('?').strip()
raw=bytearray(open('/home/claude/mk/romfs/GameData/Skill.bin','rb').read())
assert bytes(fs_.data)==bytes(raw[0x20:0x20+len(fs_.data)])
report=[]; help_skill=set(); help_item=set()
skrow={key(fs_,si['rows']+st['rs']*r):si['rows']+st['rs']*r for r in range(si['count'])}
for name,cat,stat,x2 in plan:
    nm=name.rstrip('+') if name=="Redblade's Will+" else name
    if cat in('Accessory','Spell'):
        targets=[(k,o,a) for k,o,a in roll_rows if any(t=='I' and I[p]['name']==nm for t,p in owners(k))]
        for kk,v in I.items():
            if v['name']==nm: help_item.add(kk)
    else:
        targets=[(k,o,a) for k,o,a in roll_rows if disp(k)==nm]
        for k,o in skrow.items():
            if disp(k)==nm: help_skill.add((k,nm))
    assert targets,(name,cat)
    for k,o,a in targets:
        old=cell(fs_,o,sidx[a+4]); struct.pack_into('<h',raw,0x20+o+a+4,CODE[stat])
        report.append((name,stat,x2,k,old))
open('/home/claude/statmod/romfs/GameData/Skill.bin','wb').write(raw)
statword={n:s for n,c,s,x in plan}
# descriptions
TAG=re.compile(rb'(rigger % = )\x0e\x01\x00(.)\x00\x00\x00',re.S)
def fix_msbt(src,dst,labels_words):
    dec=zstandard.ZstdDecompressor().decompress(open(src,'rb').read(),max_output_size=1<<26)
    m=msbtx.Msbt(dec); Sx={n:b for n,b,p in m.secs}
    if m.atr: m._ob=8+struct.unpack_from('<I',Sx['ATR1'],0)[0]*struct.unpack_from('<I',Sx['ATR1'],4)[0]
    assert m.encode()==dec
    done=[]
    for lab,word in labels_words.items():
        if lab not in m.labels: continue
        i=m.labels[lab]; t=m.texts[i]
        n2,c=TAG.subn(lambda mm: mm.group(1)+word.encode(),t)
        if c: m.texts[i]=n2; done.append((lab,n2))
    open(dst,'wb').write(zstandard.ZstdCompressor(level=19).compress(m.encode()))
    return done
skill_labels={}
for k,nm in help_skill:
    h=cell(fs_,skrow[k],SF[2])
    if h: skill_labels[h]=statword.get(nm) or statword.get(nm+'+')
fi_rows={key(fi,ii['rows']+it['rs']*r):ii['rows']+it['rs']*r for r in range(ii['count'])}
item_labels={}
for kk in help_item:
    h=cell(fi,fi_rows[kk],IF['ヘルプ'])
    if h: item_labels[h]=statword[I[kk]['name']]
out={}
for lang in ('USen','EUen'):
    out[lang]=(fix_msbt('/home/claude/mk/romfs/Msg/%s/Skill.msbt.zst'%lang,'/home/claude/statmod/romfs/Msg/%s/Skill.msbt.zst'%lang,skill_labels),
               fix_msbt(MOD+'Msg/%s/Item.msbt.zst'%lang,'/home/claude/statmod/romfs/Msg/%s/Item.msbt.zst'%lang,item_labels) if os.path.exists(MOD+'Msg/%s/Item.msbt.zst'%lang) else [])
import json
json.dump({'report':report,'skill_desc':[(a,b.decode('utf8','replace')) for a,b in out['USen'][0]],'item_desc':[(a,b.decode('utf8','replace')) for a,b in out['USen'][1]],'plan':plan},open('/home/claude/statmod/report.json','w'),ensure_ascii=False,indent=0)
