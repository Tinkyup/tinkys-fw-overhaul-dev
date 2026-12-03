import sys,json;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72')
from sk import SK
GD='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P=SK(GD+'Person.bin'); F=[f[0] for f in P.F]; fi=F.index
G=SK(GD+'Growth.bin')
TH=[0,20,35,80,220,440,690,910,1215,1510,1960,2560]
RK=['E','E+','D','D+','C','C+','B','B+','A','A+','S','S+']
PER_LV=21; LEVELS=50-1
TIER={  # 自動成長付与アイテム columns S,A,B,C,D,E
 0:['IID_ダ・ミナの剣＋１']*3+['IID_鉄の剣']*2+['IID_青銅の剣'],
 1:['IID_ダ・ミナの槍＋１']*3+['IID_鉄の槍']*2+['IID_青銅の槍'],
 2:['IID_ダ・ミナの斧＋１']*3+['IID_鉄の斧']*2+['IID_青銅の斧'],
 3:['IID_ダ・ミナの弓＋１']*3+['IID_鉄の弓']*2+['IID_青銅の弓'],
 4:['IID_ダ・ミナの籠手＋１']*3+['IID_鉄の籠手']*2+['IID_青銅の籠手'],
 5:['IID_魔導の杖']*6, 6:['IID_癒しの杖']*6}
def col(r): return {10:0,11:0,8:1,9:1,6:2,7:2,4:3,5:3,2:4,3:4}.get(r,5)
LORD={'カイ':['IID_アウロラの星槍'],'ディートリヒ':['IID_アンスウェラー'],'セオドラ':['IID_マハマドゥの槍'],'レダ':[],
      'ベルトラン':['IID_ザルモクシス'],'タリムーン':['IID_常夜のカタラ','IID_怨杖アーロン'],'オルヘル':[],'アナトリア':['IID_サラマンダー']}
SKN=['剣','槍','斧','弓','格闘','黒魔','白魔','特殊','歩兵','騎馬','重装','飛行','指揮']
report=[]
for k in list(P.rows):
    if not k or k.count('_')!=1 or not P.get(k,fi('支援関係')) or k=='PID_イシュマール': continue
    n=k[4:]; bits=P.get(k,fi('自動成長適用技能')) or 0
    # level 1, 0 exp, no auto-levelling
    for c,v in (('固定成長',1),('相対成長',0),('最低成長',0),('固定経験',0),('相対経験',0)): P.num(k,fi(c),v)
    ch=[]
    for i in range(13):
        if bits>>i&1:
            j=109+i; old=P.get(k,j); new=old
            while new+1<len(TH) and TH[new+1]<=TH[old]+PER_LV*LEVELS: new+=1
            if new!=old: P.num(k,j,new); ch.append(f'{SKN[i]} {RK[old]}->{RK[new]}')
    items=list(P.get(k,fi('初期アイテム')) or [])
    add=[]
    for i in range(7):
        if bits>>i&1:
            it=TIER[i][col(P.get(k,109+i))]
            if it not in items+add: add.append(it)
    if n in LORD:
        for it in LORD[n]+['IID_調合薬']:
            if it not in items+add: add.append(it)
    if add: P.strs(k,fi('初期アイテム'),items+add)
    report.append((n,ch,add))
P.save(GD+'Person.bin')
json.dump(report,open('/home/claude/p1rec/latest_join_report.json','w'),ensure_ascii=False,indent=0)
print(len(report),'recruits')
