import sys,struct,glob,collections,json;sys.path.insert(0,'/home/claude')
import msbtx
KEYS="フォトナ マーズ スミルノス クレール ジュラ カーラ アウロラ イシュマール ディートリヒ キリーク タリムーン ネイサン タホウニア トロイア カストール アナトリア セントリオン ベルトラン セオドラ カイ アンナ レダ クラプカ オルヘル アスワン マーナ コウカ".split()
cnt={k:collections.Counter() for k in KEYS}; emo={k:collections.Counter() for k in KEYS}
for p in glob.glob('/home/claude/msg_in/usen/USen/*.msbt.zst'):
    try: M,_=msbtx.load(p)
    except Exception: continue
    if not M.atr_pos: continue
    for rec in M.atr_recs:
        vals=[]
        for k in M.atr_pos:
            off=struct.unpack_from('<I',rec,k)[0]-M._ob
            if off<0 or off>=len(M.atr_tail): vals.append(''); continue
            e=M.atr_tail.find(b'\x00',off); vals.append(bytes(M.atr_tail[off:e]).decode('utf-8','replace'))
        if len(vals)>7 and vals[3] in cnt:
            cnt[vals[3]][vals[6]]+=1
            if vals[7].startswith('拠点_会話開始'): emo[vals[3]][vals[7]]+=1
json.dump({k:[cnt[k].most_common(12),emo[k].most_common(4)] for k in KEYS},open('/home/claude/lord195/expr.json','w'),ensure_ascii=False,indent=0)
for k in KEYS: print(k,sum(cnt[k].values()),[e for e,_ in cnt[k].most_common(10)], [e for e,_ in emo[k].most_common(2)])
