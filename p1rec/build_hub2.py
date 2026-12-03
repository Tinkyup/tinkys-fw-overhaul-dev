import sys,struct
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
P='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin'
F=IsFile(open(P,'rb').read()); S=Schema(F)
def tdef(iname):
    t=[S.types[i['type']] for i in S.inst if i['name']==iname][0]
    fl=t['fields']; slots=[(f[3],fl[j+1][3]) for j,f in enumerate(fl) if f[0]=='スクリプト']
    return t['rs'],slots
CH=tdef('配置'); EV=tdef('イベント範囲'); LC=tdef('ロケータ')
def grp(name):
    lo=F.find_label(name); assert lo is not None,name
    return lo,struct.unpack_from('<H',F.data,lo+0x12)[0],F.target(lo+0x20)[1]
def s(o): return F.target(o)[1] if o in F.ptr else None
def get_scripts(o,slots):
    out=[]
    for so,ao in slots:
        n=s(o+so)
        if not n: continue
        c=struct.unpack_from('<H',F.data,o+ao)[0]; arr=F.target(o+ao+8)[1] if c else None
        out.append((n,[F.target(arr+8*i)[1] for i in range(c)] if c else []))
    return out
def set_scripts(o,slots,sc):
    assert len(sc)<=len(slots),sc
    for (so,ao),item in zip(slots,sc+[None]*(len(slots)-len(sc))):
        for r in (so,ao+8): F.ptr.pop(o+r,None)
        struct.pack_into('<Q',F.data,o+so,0); struct.pack_into('<HH',F.data,o+ao,0,8)
        if item is None: continue
        name,args=item; F.set_ptr(o+so,('s',name))
        if args:
            arr=F.append(bytes(8*len(args)))
            for q,x in enumerate(args): F.set_ptr(arr+8*q,('s',x))
            struct.pack_into('<HH',F.data,o+ao,len(args),8); F.set_ptr(o+ao+8,('d',arr))
def find_rows(name,rs,label):
    lo,c,b=grp(name); return [b+rs*k for k in range(c) if s(b+rs*k+32)==label or s(b+rs*k+40)==label]
def delete_rows(name,rs,offsets):
    for at in sorted(offsets,reverse=True):
        lo,c,b=grp(name)
        for sl in [x for x in F.ptr if at<=x<at+rs]: F.ptr.pop(sl)
        F.slot_order=[x for x in F.slot_order if not at<=x<at+rs]
        del F.data[at:at+rs]
        mv=lambda x: x-rs if x>=at+rs else x
        F.ptr={mv(t):(k,mv(v) if k=='d' else v) for t,(k,v) in F.ptr.items()}
        F.slot_order=[mv(t) for t in F.slot_order]
        for l in F.labels: l[0]=mv(l[0])
        lo,c,b=grp(name); struct.pack_into('<H',F.data,lo+0x12,c-1)
        for k in range(c-1): struct.pack_into('<H',F.data,b+rs*k+0x10,k)
def append_row(name,rs,tmpl):
    """copy row bytes at tmpl to the end of group `name`; returns the new row offset"""
    tbytes=bytes(F.data[tmpl:tmpl+rs]); tptr={t-tmpl:F.ptr[t] for t in F.ptr if tmpl<=t<tmpl+rs}
    lo,c,b=grp(name); end=b+rs*c
    F.insert(end,rs); lo,c,b=grp(name)
    F.data[end:end+rs]=tbytes
    for rel,v in tptr.items(): F.ptr[end+rel]=v
    gid=max(struct.unpack_from('<H',F.data,b+rs*k+0x16)[0] for k in range(c))
    struct.pack_into('<H',F.data,end+0x10,c); struct.pack_into('<H',F.data,end+0x16,gid+1)
    struct.pack_into('<H',F.data,lo+0x12,c+1)
    return end
log=[]
# 1. drop the outdoor rows for Castor, Bertrand, Aurora
rs,sl=CH
offs=[o for lab in ('カストール_FW','ベルトラン_FW','アウロラ_FW') for o in find_rows('キャラ_A1_1部',rs,lab)]
assert len(offs)==3,offs; delete_rows('キャラ_A1_1部',rs,offs); log.append('removed 3 A1 rows')
# 2. Castor: his vanilla cell rows become talkable through the bars (Cai-route cell talk setup)
ACC_C=('アクセス範囲上書',['6.9','-2.1','-25.9','-11.6','3.5','2.0','0.0'])
for o in find_rows('キャラ_A50_1部',rs,'PID_カストール'):
    sc=get_scripts(o,sl); names=[n for n,_ in sc]
    if '!日時以後' not in names: continue          # the "Cai visiting" row stays as is
    if '曜日指定' in names:   # Wed/Fri row
        sc=[x for x in sc if x[0]!='CharaPenetrateAndRotateDisable']+[('月会話',[]),ACC_C]
    else:                    # daily row: stand at the talkable cell spot, like on Cai's route
        sc=[x for x in sc if x[0]!='アニメ再生']+[('自由行動',[]),('月会話',[]),ACC_C,('キャラアクセス通過チェック無効化',[])]
        struct.pack_into('<4f',F.data,o+80,7.8,-2.1,-28.7,-12.0)
    set_scripts(o,sl,sc); log.append(('Castor',sc))
# 3. Bertrand: his cell, every route except his own, unless the game already placed him
dante=find_rows('キャラ_A1_1部',rs,'PID_ダンテ')[0]
o=append_row('キャラ_A50_1部',rs,dante)
F.set_ptr(o+32,('s','PID_ベルトラン')); F.set_ptr(o+40,('s','ベルトラン_FW'))
struct.pack_into('<4f',F.data,o+80,-21.5,-2.1,-21.6,43.9)
set_scripts(o,sl,[('!キャラ配置済',['地下牢ベルトラン']),('!キャラ配置済',['ベルトラン']),('!主人公',['BEL']),
                  ('月会話',[]),('アクセス範囲上書',['-18.4','-2.1','-18.5','44.8','5.0','2.8','0.0']),('キャラアクセス通過チェック無効化',[])])
log.append('Bertrand cell row')
# 4. Aurora: her room behind the temple (A100), her vanilla spots
dante=find_rows('キャラ_A1_1部',rs,'PID_ダンテ')[0]
for days,pos in ((['月','木','日'],(0.0,1.0,-25.2,9.0)),(['火','水','金','土'],(-12.4,0.9,-22.9,-76.6))):
    o=append_row('キャラ_A100_1部',rs,dante)
    F.set_ptr(o+32,('s','PID_アウロラ')); F.set_ptr(o+40,('s','アウロラ_FW'))
    struct.pack_into('<4f',F.data,o+80,*pos)
    set_scripts(o,sl,[('曜日指定',days),('!キャラ配置済',['アウロラ']),('自由行動',[]),('月会話',[])])
log.append('Aurora room rows x2')
# 5. sewer / arena underground / Aurora's room passages for every route (copies for non-Cai routes)
def dup_noncai(group,rsd,slots,label,drop=(),swap=None):
    src=find_rows(group,rsd,label); assert len(src)==1,(group,label,src)
    sc=get_scripts(src[0],slots)
    new=[]
    for n,a in sc:
        if n=='主人公' and a==['KAI']: new.append(('!主人公',['KAI'])); continue
        if n in drop: continue
        if swap and n in swap: a=swap[n]
        new.append((n,a))
    o=append_row(group,rsd,src[0]); set_scripts(o,slots,new); log.append((group,label,new))
rse,sle=EV; rsl,sll=LC
dup_noncai('イベント_A1',rse,sle,'A60へ',drop=('既読済',))
dup_noncai('イベント_A50',rse,sle,'A60-闘技場地下区画側へ')
for lab,msg in (('地下道の扉-アウロラ私室側施錠',None),('地下道の扉-アウロラ私室側解放',None),('地下道の扉-地下牢側施錠',None),('地下道の扉-地下牢側解放',None)):
    src=find_rows('イベント_A60',rse,lab)[0]; sc=dict(get_scripts(src,sle))
    swap={'イベント会話':['MID_LGV_XXX_FW_A60Lock_m01']} if 'イベント会話' in sc else {'DoorOpen_A60':['MID_LGV_XXX_FW_A60Open_m01']+sc['DoorOpen_A60'][1:]}
    dup_noncai('イベント_A60',rse,sle,lab,swap=swap)
dup_noncai('ロケータ_A50_Vファストトラベル',rsl,sll,'ファストトラベル_闘技場地下区画')
dup_noncai('ロケータ_A60_Vファストトラベル',rsl,sll,'ファストトラベル_下水道')
open(P,'wb').write(F.encode())
for x in log: print(x)
