import sys,re,json;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72');sys.path.insert(0,'/home/claude/p1rec')
from sk import SK
import glist
GD='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P=SK(GD+'Person.bin'); B=SK('/home/claude/p1rec/Person.before_latestjoin.bin'); I=SK(GD+'Item.bin')
F=[f[0] for f in P.F]; fi=F.index; J=fi('初期アイテム')
G=glist.load(GD+'Growth.bin')
MAT=['木製の','青銅の','鉄の','ダ・ミナの','銀の']; NOUN=['剣','槍','斧','弓','籠手']
def generic(it):
    m=re.fullmatch(r'IID_('+'|'.join(MAT)+r')('+'|'.join(NOUN)+r')(?:＋(\d|[１-９]))?',it)
    if not m: return None
    plus=m.group(3); plus=int(plus.translate(str.maketrans('１２３４５６７８９','123456789'))) if plus else 0
    return (m.group(2),(MAT.index(m.group(1)),plus))
HEAL=['IID_傷薬','IID_調合薬','IID_特効薬']
TIER={0:'剣',1:'槍',2:'斧',3:'弓',4:'籠手'}
AGT={k:[f'IID_ダ・ミナの{v}＋１']*3+[f'IID_鉄の{v}']*2+[f'IID_青銅の{v}'] for k,v in TIER.items()}
AGT[5]=['IID_魔導の杖']*6; AGT[6]=['IID_癒しの杖']*6
def col(r): return {10:0,11:0,8:1,9:1,6:2,7:2,4:3,5:3,2:4,3:4}.get(r,5)
LORD={'カイ':['IID_アウロラの星槍'],'ディートリヒ':['IID_アンスウェラー'],'セオドラ':['IID_マハマドゥの槍'],
      'ベルトラン':['IID_ザルモクシス'],'タリムーン':['IID_常夜のカタラ','IID_怨杖アーロン'],'オルヘル':[],'アナトリア':['IID_サラマンダー']}
report={}
for k in list(P.rows):
    if not k or k.count('_')!=1 or not P.get(k,fi('支援関係')) or k=='PID_イシュマール': continue
    n=k[4:]
    if n=='レダ': continue
    base=list(B.get(k,J) or [])
    g=G.get('GLID_'+n,{})
    rows=[e for c,e in g.items() if 1<=c<=8 and e and not any(x.startswith('GLID_') for _,x in e)]
    fin=[]
    for e in rows:
        last=e[-1][1]
        if last!='なし': fin.append('IID_'+last)
    weap_rows=any(generic('IID_'+x) or ('IID_'+x) in I.rows and I.get('IID_'+x,4) in (0,1,2,3,4) for e in rows for _,x in e)
    cand=base+fin
    bits=P.get(k,fi('自動成長適用技能')) or 0
    for i in range(7):
        if bits>>i&1 and (i>=5 or not weap_rows):
            cand.append(AGT[i][col(P.get(k,109+i))])
    if n in LORD: cand+=LORD[n]+['IID_調合薬']
    # reduce
    out=[]; best={}; heal=None
    for it in cand:
        assert it in I.rows,(n,it)
        gk=generic(it)
        if gk:
            t,r=gk
            if t not in best or r>best[t][1]: best[t]=(it,r)
            continue
        if it in HEAL:
            if heal is None or HEAL.index(it)>HEAL.index(heal): heal=it
            continue
        if it not in out: out.append(it)
    # upgrade every generic to at least the tier its current rank earns; fill flagged weapon types left empty
    ti={v:kk for kk,v in TIER.items()}
    for t in list(best):
        ag=AGT[ti[t]][col(P.get(k,109+ti[t]))]; r=generic(ag)[1]
        if r>best[t][1]: best[t]=(ag,r)
    kinds={I.get(x,4) for x in out}
    for i in range(5):
        if bits>>i&1 and TIER[i] not in best and i not in kinds:
            ag=AGT[i][col(P.get(k,109+i))]; best[TIER[i]]=(ag,generic(ag)[1])
    gen=[best[t][0] for t in NOUN if t in best]
    final=gen+out+([heal] if heal else [])
    P.strs(k,J,final); report[n]=final
P.save(GD+'Person.bin')
json.dump(report,open('/home/claude/p1rec/tierfix_report.json','w'),ensure_ascii=False)
print(len(report))
