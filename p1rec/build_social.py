import sys,struct,json,os,zstandard
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/work72')
from sk import SK
from dump import cell,key
import msbtx
GD='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
# 1. bond table: append Fortuna, Castor, Mahna (upper-triangular affinity matrix, kept square)
R=SK(GD+'Reliance.bin'); ins=R.i; t=R.t
keys=[key(R.K,ins['rows']+t['rs']*r) for r in range(ins['count'])]
NEW=['RID_フォトナ','RID_カストール','RID_マーナ']
assert not any(k in keys for k in NEW)
SPECIAL={('RID_カイ','RID_カストール'):3,('RID_アウロラ','RID_カストール'):3,('RID_セントリオン','RID_カストール'):2}
def aff(a,b):
    if a=='RID_イシュマール' or b=='RID_イシュマール': return 4
    return SPECIAL.get((a,b),SPECIAL.get((b,a),1))
def set_u8(k,vals):
    a=R.rows[k]+t['fields'][0][3]; arr=R.K.append(bytes(vals))
    struct.pack_into('<HH',R.K.data,a,len(vals),1); R.K.set_ptr(a+8,('d',arr))
for n in NEW: R.clone('RID_カイ',n)
allk=keys+NEW; N=len(allk)
for i,k in enumerate(allk):
    old=[int(x,16) for x in cell(R.K,R.rows[k],t['fields'][0])] if k in keys else []
    vals=(old[:len(keys)] if old else [0]*len(keys))+[0]*len(NEW)
    for j in range(len(keys),N):
        if j>i: vals[j]=aff(k,allk[j])
    if k in NEW:
        for j in range(N): vals[j]=aff(k,allk[j]) if j>i else 0
    set_u8(k,vals)
R.save(GD+'Reliance.bin')
# 2. Person: bond links
P=SK(GD+'Person.bin'); pi=[f[0] for f in P.F].index('支援関係')
LINK={'フォトナ':'RID_フォトナ','カストール':'RID_カストール','マーナ':'RID_マーナ','マーズ':'RID_マーズ','スミルノス':'RID_スミルノス','クレール':'RID_クレール','ジュラ':'RID_ジュラ','カーラ':'RID_カーラ'}
for k,r in LINK.items(): P.sptr('PID_'+k,pi,r)
P.save(GD+'Person.bin')
# 3. Profile: Fortuna's facility-talk code and tastes; likes for Castor and Mahna
PF=SK('/home/claude/gd/x/GameData/Profile.bin'); pn=[f[0] for f in PF.F]; ix=lambda n:pn.index(n)
def prof(k,code=None,food=None,like=None,dislike=None):
    if code: PF.sptr(k,ix('施設会話用識別子'),code)
    for f,v in (food or {}).items(): PF.num(k,ix(f),v)
    if like is not None: PF.strs(k,ix('分類_好'),like)
    if dislike is not None: PF.strs(k,ix('分類_嫌'),dislike)
prof('PRF_フォトナ','Fot',{'甘味':3,'珍味':2,'苦味':0},['宝石','高級品','芸術','花','飲み物'],['遺物'])
prof('PRF_カストール',None,{'肉':3,'辛味':2,'甘味':0},['刃物','酒','戦闘','鍛錬'],['本'])
prof('PRF_マーナ',None,{'甘味':2,'苦味':2,'肉':0},['音楽','芸術','宝石','高級品'],['花'])
PF.save(GD+'Profile.bin')
# 4. gift + meal lines (USen, CNzh)
S=json.load(open('/home/claude/p1rec/social_text.json',encoding='utf8'))
EXPR=json.load(open('/home/claude/lord195/expr.json',encoding='utf8'))
def ok_expr(key_,e):
    have={x for x,_ in EXPR[key_][0]}
    return e if e in have else next(x for x in ('喜び同意','同意','期待','') if x in have or x=='')
def fields(M,rec):
    out=[]
    for k in M.atr_pos:
        off=struct.unpack_from('<I',rec,k)[0]-M._ob; e=M.atr_tail.find(b'\x00',off); out.append(bytes(M.atr_tail[off:e]).decode())
    return out
def add_str(M,s):
    off=M._ob+len(M.atr_tail); M.atr_tail=bytes(M.atr_tail)+s.encode()+b'\x00'; return off
def setf(M,idx,val):
    rec=M.atr_recs[-1]; struct.pack_into('<I',rec,M.atr_pos[idx],add_str(M,val))
GEXPR={'BIRTHDAY':'歓喜','LESS':'同意','NORMAL':'喜び同意','MORE':'歓喜'}
for lang,li in (('USen',0),('CNzh',1)):
    src=f'/home/claude/msg_in/usen/{lang}/'; dst=f'/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/{lang}/'
    G,_=msbtx.load(src+'GiftReaction.msbt.zst')
    for a,d in S['gift'].items():
        for kind in ('BIRTHDAY','LESS','NORMAL','MORE'):
            base=f'MID_GiftReaction_Gratitude_{kind}_{a}_m01'; tb=f'MID_GiftReaction_Gratitude_{kind}_Noc_m01'
            G.add(base,b'<TH>\x00',tb)
            G.add(base+'_001',(d[kind][li]+'\x00').encode(),tb+'_001')
            setf(G,3,d['key']); setf(G,6,ok_expr(d['key'],GEXPR[kind]))
    open(dst+'GiftReaction.msbt.zst','wb').write(zstandard.ZstdCompressor(level=19).compress(G.encode()))
    M,_=msbtx.load(src+'Meal.msbt.zst')
    for a,d in S['meal'].items():
        for blk in ('m01','m02','m03'):
            for n,(e,mot,en,cn) in enumerate(d[blk],1):
                lab=f'MID_SV_Meal_{a}_{blk}_{n:02d}'
                M.add(lab,((en,cn)[li]+'\x00').encode(),f'MID_SV_Meal_Noc_{blk}_{n:02d}')
                setf(M,3,d['key']); setf(M,7,f'施設_キャラモーション再生({ok_expr(d["key"],e)}, {mot})')
    open(dst+'Meal.msbt.zst','wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
    for fn in ('GiftReaction','Meal'):
        A,_=msbtx.load(src+fn+'.msbt.zst'); B,_=msbtx.load(dst+fn+'.msbt.zst')
        assert all(bytes(A.texts[A.labels[l]])==bytes(B.texts[B.labels[l]]) for l in A.labels)
        print(lang,fn,len(A.labels),'->',len(B.labels))
print('done')
