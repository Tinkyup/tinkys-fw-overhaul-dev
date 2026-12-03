import sys,struct,json,os,zstandard
sys.path.insert(0,'/home/claude')
import msbtx
T=json.load(open('/home/claude/p1rec/scout_text.json',encoding='utf8'))
INFO=json.load(open('/home/claude/p1rec/scoutinfo_text.json',encoding='utf8'))
def fields(M,rec):
    out=[]
    for k in M.atr_pos:
        off=struct.unpack_from('<I',rec,k)[0]-M._ob
        e=M.atr_tail.find(b'\x00',off); out.append(bytes(M.atr_tail[off:e]).decode('utf-8'))
    return out
def add_str(M,s):
    off=M._ob+len(M.atr_tail); M.atr_tail=bytes(M.atr_tail)+s.encode()+b'\x00'; return off
def add(M,label,text,like,speaker=None,expr=None,clear_cond=False):
    assert label not in M.labels,label
    M.add(label,(text+'\x00').encode(),like)
    if speaker is None: return
    rec=M.atr_recs[-1]; pos=M.atr_pos
    if clear_cond: struct.pack_into('<I',rec,pos[0],add_str(M,''))
    struct.pack_into('<I',rec,pos[3],add_str(M,speaker))
    struct.pack_into('<I',rec,pos[6],add_str(M,expr))
# Noctula's set is the template: m01 x3, m02 x2, m03 x1, m04 x2
SHAPE=[('m01','en','cn',3),('m02','en2','cn2',2),('m03','en3','cn3',1),('m04','en4','cn4',2)]
EXPR=json.load(open('/home/claude/lord195/expr.json',encoding='utf8'))
PREF={'m01':[['期待'],['同意','ニコ','真剣'],['喜び同意','期待']],
      'm02':[['喜び同意','歓喜'],['歓喜','ニコ','喜び同意']],
      'm03':[['悲しみ同意','同意','呆れ2','']],
      'm04':[['同意','期待',''],['悲しみ否定','否定','呆れ2','真剣','']]}
MNA={'m01':['企み','悪意','企み'],'m02':['喜び同意','企み'],'m03':['呆れ2'],'m04':['悪意','呆れ2']}
def expr_for(abbr,block,i):
    if abbr=='Mna': return MNA[block][i]
    have={e for e,_ in EXPR[T[abbr]['key']][0]}
    return next((e for e in PREF[block][i] if e=='' or e in have),'')
def build(lang,src,dst):
    M,_=msbtx.load(os.path.join(src,'Scout.msbt.zst'))
    for abbr,d in T.items():
        for block,ek,ck,n in SHAPE:
            lines=d[ek if lang=='USen' else ck]; assert len(lines)==n,(abbr,block)
            base=f'MID_LGV_Scout_{abbr}_{block}'
            add(M,base,'<TH>',f'MID_LGV_Scout_Noc_{block}')
            for i,line in enumerate(lines,1):
                add(M,f'{base}_{i:03d}',line,f'MID_LGV_Scout_Noc_{block}_{i:03d}',d['key'],expr_for(abbr,block,i-1))
    # gold-recruit blocks (Dante's set as template; route gates cleared so each line always plays)
    GT={'m05':['001','003','009'],'m06':['001','003'],'m07':['001'],'m08':['001','002']}
    GX={'m05':[['期待'],['真剣','同意'],['企み','期待']],'m06':[['喜び同意','歓喜'],['ニコ','喜び同意']],'m07':[['悲しみ同意','同意','']],'m08':[['悲しみ否定','否定','呆れ2',''],['','']]}
    for abbr,d in T.items():
        for block,lines in d.get('gold',{}).items():
            lines=lines['en' if lang=='USen' else 'cn']; base=f'MID_LGV_Scout_{abbr}_{block}'
            add(M,base,'<TH>',f'MID_LGV_Scout_Dan_{block}')
            for i,line in enumerate(lines):
                have={e for e,_ in EXPR[d['key']][0]}
                ex=next((e for e in GX[block][i] if e=='' or e in have),'')
                add(M,f'{base}_{i+1:03d}',line,f'MID_LGV_Scout_Dan_{block}_{GT[block][i]}',d['key'],ex,clear_cond=True)
    os.makedirs(dst,exist_ok=True)
    open(os.path.join(dst,'Scout.msbt.zst'),'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
    I,_=msbtx.load(os.path.join(src,'ScoutInfo.msbt.zst'))
    for abbr,d in INFO.items():
        add(I,f'MID_ScoutInfo_Characteristic_{abbr}',d['en' if lang=='USen' else 'cn'],'MID_ScoutInfo_Characteristic_Noc')
    open(os.path.join(dst,'ScoutInfo.msbt.zst'),'wb').write(zstandard.ZstdCompressor(level=19).compress(I.encode()))
def verify(lang,src,dst):
    for fn in ('Scout.msbt.zst','ScoutInfo.msbt.zst'):
        A,_=msbtx.load(os.path.join(src,fn)); B,_=msbtx.load(os.path.join(dst,fn))
        for l in A.labels:
            assert bytes(A.texts[A.labels[l]])==bytes(B.texts[B.labels[l]]),l
            if A.atr_pos: assert fields(A,A.atr_recs[A.labels[l]])==fields(B,B.atr_recs[B.labels[l]]),l
        print(lang,fn,len(A.labels),'->',len(B.labels))
    B,_=msbtx.load(os.path.join(dst,'Scout.msbt.zst'))
    for l in ['MID_LGV_Scout_Fot_m05_001','MID_LGV_Scout_Fot_m08_002','MID_LGV_Scout_Fot_m04_002','MID_LGV_Scout_Mar_m01_001','MID_LGV_Scout_Mna_m01_001','MID_LGV_Scout_Seo_m04_002']:
        print('  ',l,repr(bytes(B.texts[B.labels[l]]).decode()[:70]),[f for f in fields(B,B.atr_recs[B.labels[l]]) if f])
    C,_=msbtx.load(os.path.join(dst,'ScoutInfo.msbt.zst'))
    print('  ',repr(bytes(C.texts[C.labels['MID_ScoutInfo_Characteristic_Mar']]).decode()))
if __name__=='__main__':
    for lang in ('USen','CNzh'):
        src=f'/home/claude/msg_in/usen/{lang}'; dst=f'/home/claude/p1rec/Msg/{lang}'
        build(lang,src,dst); verify(lang,src,dst)
