"""Apply after playable Lind, his icon pass and Solel's third personal."""
from lind_data import *
import msbtx,zstandard
UP=LEARN+'＋'
HELPER='SID_[e]FW_終祷[毒]'
SOUL='SID_FW_SolSoul'
HELP='MSID_H_FW_LastRitesPlus'
TEXT={'USen':'Grants Hit+15 and Crit+10 if foe is below full HP.\nGrants Hit+15 and Crit+10 if foe is poisoned.\nBoth effects can stack.',
      'CNzh':'敌人生命值未满时，命中+15、必杀+10。\n敌人中毒时，命中+15、必杀+10。\n两种效果可叠加。'}
# Accept the exact pre-stacking outputs from c0e726c8 on upgrade.
PREVIOUS={
    'GameData/Skill.bin': 'c912314fd53c1f11cdb58ab9c84b3d7a3befbe91c58f39e4e76cf162e1b08e10',
    'Msg/USen/Skill.msbt.zst': '3c818b3edfad6844a155591e4332f9ae2062742732bdccce927920e967937b18',
    'Msg/CNzh/Skill.msbt.zst': '3c8fee07b9876a79f553f88903bf392c9e70aeeea7171b6b7d5de22714a05022',
}
backup=HERE/'bak_lindrites'
def source(rel):
    p=SRC/rel
    b=backup/rel
    if not b.exists():
        b.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,b)
    return p,b

def build():
    p,b=source('GameData/Skill.bin')
    s=SK(b)
    assert list(s.rows)[-3:]==[LEARN,SOUL,PAD]
    n=u(s.K,s.o(LEARN)+22)
    assert n==4165
    # 6FF85C walks ascending skill numbers. Keep the two tiers adjacent.
    insert(s.K,'スキル',lambda o:key(s.K,o)==LEARN,UP,s.i['count']-2,n+1)
    insert(s.K,'スキル',lambda o:key(s.K,o)==LEARN,HELPER,s.i['count'],n+3)
    s.reload()
    setu(s.K,s.o(SOUL)+22,n+2)
    setu(s.K,s.o(PAD)+22,n+4)
    s.num(LEARN,12,1)
    s.nested(LEARN,31,[[UP]])
    s.num(UP,12,2)
    s.sptr(UP,1,'MID_Plus')
    s.strs(UP,119,[HELPER])
    for k in (UP,HELPER):s.sptr(k,2,HELP)
    # Poison Killer checks foe status without an HP threshold.
    poison='SID_毒殺し'
    for j in range(22,30):s.num(HELPER,j,s.get(poison,j))
    for j,v in {8:0,15:0,140:4}.items():s.num(HELPER,j,v)
    s.nested(HELPER,30,[[UP]])
    s.nested(HELPER,33,s.get(poison,33))
    outputs={p:s.K.encode()}
    p,b=source('GameData/Growth.bin')
    f=IsFile(b.read_bytes())
    i,t=table(f,'技能習得')
    rs=t['rs']
    assert rs==72
    h=f.find_label(LID)
    count=u(f,h+18)
    start=f.target(h+32)[1]
    src=start+rs
    dest=start+3*rs
    assert f.target(src+40)[1]==LEARN and f.target(dest-rs+40)[1]==PLUS
    assert {o-src for o in f.ptr if src<=o<src+rs}=={8,40}
    ids=[]
    for a in range(i['rows'],i['rows']+48*i['count'],48):
        ids.append(u(f,a+22))
        if u(f,a+18):
            off=f.target(a+32)[1]
            ids.extend(u(f,off+rs*j+22) for j in range(u(f,a+18)))
    f.insert(dest,rs)
    f.data[dest:dest+rs]=f.data[src:src+rs]
    ptr(f,dest+8,LID)
    ptr(f,dest+40,UP)
    setu(f,dest+22,max(ids)+1)
    f.data[dest+32]=35
    setu(f,f.find_label(LID)+18,count+1)
    for j in range(3,count+1):setu(f,start+j*rs+16,j)
    outputs[p]=f.encode()
    for lang,text in TEXT.items():
        assert len(text.splitlines())<=3 and max(map(len,text.splitlines()))<=(24 if lang=='CNzh' else 55)
        p,b=source('Msg/'+lang+'/Skill.msbt.zst')
        m,_=msbtx.load(str(b))
        m.add(HELP,text.encode()+b'\0','MSID_H_FW_LastRites')
        outputs[p]=zstandard.ZstdCompressor(level=16).compress(m.encode())
    for p,data in outputs.items():
        rel=p.relative_to(SRC)
        current=p.read_bytes()
        if current not in (data,(backup/rel).read_bytes()):
            assert hashlib.sha256(current).hexdigest()==PREVIOUS.get(str(rel)),p
        if p.suffix=='.bin':Schema(IsFile(data))
    for p,data in outputs.items():
        if p.read_bytes()!=data:p.write_bytes(data)
        print(p.name,hashlib.sha256(data).hexdigest()[:16])
def check(root):
    s=SK(root/'GameData/Skill.bin')
    old=SK(backup/'GameData/Skill.bin')
    assert set(s.rows)-set(old.rows)=={UP,HELPER}
    for k in old.rows:
        if k and k!=LEARN:
            assert all(s.get(k,j)==old.get(k,j) for j in range(len(s.F))),k
            if k not in (SOUL,PAD):assert u(s.K,s.o(k)+22)==u(old.K,old.o(k)+22)
    assert [u(s.K,s.o(k)+22) for k in (LEARN,UP,SOUL,HELPER,PAD)]==list(range(4165,4170))
    assert [s.get(k,12) for k in (LOW,LEARN,UP,SOUL,HELPER)]==[0,1,2,0,0]
    assert s.get(UP,119)==[HELPER] and s.get(HELPER,30)==[[UP]]
    assert s.get(LEARN,31)==[[UP]] and s.get(UP,1)=='MID_Plus'
    assert s.get(HELPER,33)==[['SID_毒']]
    for k in (LEARN,UP):
        assert [s.get(k,j) for j in (22,23,24,25,33)]==[0,1013,6,1012,[]]
    assert all(s.get(HELPER,j)==s.get('SID_毒殺し',j) for j in range(22,30))
    for wounded in (False,True):
        for poison in (False,True):
            def bonus(rows):
                return tuple(sum(s.get(k,j) for k in rows if
                                 (poison if s.get(k,33) else wounded)) for j in (61,63))
            count=int(wounded)+int(poison)
            assert bonus([LEARN])==(15*wounded,10*wounded)
            assert bonus([UP,HELPER])==(15*count,10*count)
            print('wounded',wounded,'poison',poison,'Hit/Crit',bonus([UP,HELPER]))
    f=IsFile((root/'GameData/Growth.bin').read_bytes())
    h=f.find_label(LID)
    start=f.target(h+32)[1]
    rows=[(f.data[o+32],f.target(o+40)[1]) for o in range(start,start+72*u(f,h+18),72) if f.data[o+32]]
    assert rows==[(1,BASE),(20,LEARN),(35,PLUS),(35,UP),(100,PRE)],rows
    for lang,text in TEXT.items():
        m,_=msbtx.load(str(root/f'Msg/{lang}/Skill.msbt.zst'))
        assert m.texts[m.labels[HELP]]==text.encode()+b'\0'
    print('Last Rites tiers, conditions, lessons, unaffected skills and text OK')
if __name__=='__main__':
    if len(sys.argv)==1:build()
    check(Path(sys.argv[1]) if len(sys.argv)>1 else SRC)
