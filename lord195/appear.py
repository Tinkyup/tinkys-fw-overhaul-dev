import sys,json;sys.path.insert(0,'/home/claude/lord195')
from hubdump import *
T="フォトナ マーズ スミルノス クレール ジュラ カーラ アウロラ イシュマール ディートリヒ キリーク タリムーン ネイサン タホウニア トロイア ボナパルテ トビヤス カストール アナトリア セントリオン ベルトラン セオドラ カイ アンナ レダ クラプカ オルヘル アスワン マーナ コウカ ティアラ ウーシュラ ゲイツ ペペ ファビオ ディエゴ サラン バッカニア".split()
out={k:[] for k in T}
for path in sys.argv[1:]:
    F,t=load(path)
    for g in all_groups(F):
        try: rows=group_rows(F,t,g)
        except Exception: continue
        for r in rows:
            k=(r['pid'] or '')[4:]
            if k in out and r['label'] and not r['label'].endswith('_FW'):
                out[k].append((path.split('/')[-1],g,r['label'],r['pos'],r['scripts']))
json.dump(out,open('/home/claude/lord195/appear.json','w'),ensure_ascii=False)
for k,v in out.items():
    p1=[x for x in v if '1部' in x[1]]
    print(k,len(v),'part1:',len(p1))
