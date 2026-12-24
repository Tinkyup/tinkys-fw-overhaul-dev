"""Owner, 2026-12-24: "All medallion units should have a battalion". Medallion units = enemies with one of the star skills the game marks
with a medal, SID_将星 (General) / SID_大将星 (Commander). Every Dispos row of one that is on foot and has no battalion gets one.

Only on foot: when a unit is made (131072 0x6D3Bxx, 1.2 0x6D3D88) the game drops the row's battalion unless the class has 配備 1, so
mounted classes (配備 2, the mount takes that place) and monsters / dragons (0) cannot hold one. The rank a battalion asks for is given
to the unit there.
- The battalion: the one the same character already leads in Part 3 (OWN), else p1rec/enemy_ai_pass4.py's table by first weapon and chapter.
- AI_AT_Attack / AI_AT_ArtsAttack rows also get the AI that uses the gambit (argument 1 = every other turn, as in that pass). Scripted AI,
  the gods and healers keep theirs.
- _Display maps (battle preparations) get the same as their battle map. SC11_11_Display group END (after the battle) is left alone.
Original Difficulty: DispoN is never touched (native 1.2); 131072 builds revert the log in make_nodiff.py.

argv: [romfs folder] [--backup folder] [--log file]. Always built from the backup; idempotent; the result is read back and compared."""
import sys,re,json,shutil,struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'p1rec'),str(root),str(root/'gd')]
from isfile import IsFile
from part3_mix_data import Table,cell
STAR={'SID_将星','SID_大将星'};BRAWL,ASSAULT='LID_乱闘兵団','LID_ダグザ突撃兵団'
LEGION={0:('LID_ダグザ戦士隊',ASSAULT,BRAWL),1:('LID_ダグザ槍兵隊',ASSAULT,BRAWL),2:('LID_ダグザ戦士隊',ASSAULT,BRAWL),
        3:('LID_ダグザ弓兵隊','LID_ダグザ弓兵隊',ASSAULT),4:('LID_ダグザ戦士隊',ASSAULT,BRAWL),5:('LID_炎魔法兵団','LID_氷魔法兵団','LID_雷魔法兵団')}
OWN={'ブレザ':ASSAULT,'ディートリヒ':BRAWL,'ベルトラン':BRAWL,'タリムーン':'LID_突撃攪乱兵団','セオドラ':BRAWL,'アナトリア':'LID_炎魔法兵団',
     'オリンピア':'LID_炎魔法兵団','レダ':ASSAULT,'バーン・バーン':BRAWL,'ギルキルス':BRAWL,'ウーシュラ':BRAWL,'ヒョウシ':BRAWL,
     'ダグザ':BRAWL,'ライラー人':'LID_雷魔法兵団'}   # the last two lead none elsewhere: axe, magic
GODS=('ダグザ','ライラー人');SKIP={('SC11_11_Display','END')}
GAMES=root/'out143/04007EF01F8AE000/Mods/romfs/GameData'
FILES,ROWS=30,51

def tier(fn):   # enemy_ai_pass4.py
    m=re.match(r'SC(\d\d|XX)_(\d\d)',fn)
    if m and m[1] in('11','12','13','14'):return 0 if int(m[2])<=7 else 1
    return 2 if m and m[1]=='00' and int(m[2])>=7 else 1
def parse(raw):
    T=Table(raw);t=T.S.types[T.S.inst[0]['type']];return T.K,t['rs'],{f[0]:f for f in t['fields']}
def rows(K,rs,F):
    for lo,nm in K.labels:
        try:n=struct.unpack_from('<H',K.data,lo+0x12)[0];slot=K.target(lo+0x20)
        except Exception:continue
        if nm!='配置' and slot and slot[0]=='d':
            for r in range(n):yield nm,r,slot[1]+rs*r
def main(argv):
    def opt(name,default):
        if name not in argv:return default
        i=argv.index(name);v=Path(argv[i+1]);del argv[i:i+2];return v
    backup=opt('--backup',root/'p1rec/bak_starbattalions');log=opt('--log',root/'p1rec/ai_changes5.json')
    G=(Path(argv[0]) if argv else GAMES.parent)/'GameData'
    table=lambda n:Table(next(p for p in (G/n,GAMES/n,root/'gd/x/GameData'/n) if p.exists()).read_bytes())
    P,J,I,L=(table(n+'.bin') for n in ('Person','Job','Item','Legion'))
    pn,jn,iname,ln=('個人','兵種','アイテム',L.S.inst[0]['name']);pr,jr,ir,lr=P.rows(pn),J.rows(jn),I.rows(iname),L.rows(ln)
    assert {x for v in LEGION.values() for x in v}|set(OWN.values())<=set(lr)
    out=[];count=0
    for path in sorted((G/'Dispos').glob('*.bin')):
        keep=backup/path.name;raw=keep.read_bytes() if keep.exists() else path.read_bytes()
        K,rs,F=parse(raw)
        if '軍団兵' not in F:continue
        changes=[]
        for nm,r,o in rows(K,rs,F):
            g=lambda f:cell(K,o,F[f]);pid=g('個人')
            if g('軍')!=1 or pid not in pr or g('軍団兵') or (path.stem,nm) in SKIP or not STAR&set(P.get(pn,pr[pid],'強制スキル') or []):continue
            if J.get(jn,jr[P.get(pn,pr[pid],'兵種')],'配備')!=1:continue
            who=pid.split('_')[-1].removesuffix('替')
            kinds=[I.get(iname,ir[i],'種類') for i in (g('アイテム'+c) for c in '１２３４５') if i in ir and I.get(iname,ir[i],'用途')==1]
            kinds=[k for k in kinds if k in LEGION]
            new={'軍団兵':OWN.get(who) or LEGION[kinds[0]][tier(path.stem)]}
            if g('攻撃') in('AI_AT_Attack','AI_AT_ArtsAttack') and who not in GODS:
                new|={'攻撃':'AI_AT_GambitAttackToArtsAttackEach' if kinds and min(kinds)<5 else 'AI_AT_GambitAttack','攻撃引数':'1'}
            for f,v in new.items():
                if g(f)!=v:changes.append(dict(group=nm,idx=r,pid=pid,field=f,old=g(f),new=v));K.set_ptr(o+F[f][3],('s',v))
            count+=1;print(path.stem,nm,r,pid,*new.values())
        if not changes:continue
        now=K.encode();A,B=parse(raw),parse(now);want={(c['group'],c['idx'],c['field']):c['new'] for c in changes}
        x,y=list(rows(*A)),list(rows(*B));assert [v[:2] for v in x]==[v[:2] for v in y] and A[0].labels==B[0].labels
        for (nm,r,a),(_,_,b) in zip(x,y):
            assert A[0].data[a+16:a+32]==B[0].data[b+16:b+32]
            for f in A[2]:assert cell(B[0],b,B[2][f])==want.get((nm,r,f),cell(A[0],a,A[2][f])),(path.stem,nm,r,f)
        if keep.exists():assert path.read_bytes() in (now,raw),path.name+': changed since the backup'
        else:backup.mkdir(parents=True,exist_ok=True);shutil.copy2(path,keep)
        path.write_bytes(now);out.append(dict(file=path.name,new_file=False,changes=changes))
    assert (len(out),count)==(FILES,ROWS),(len(out),count)
    log.write_text(json.dumps(out,ensure_ascii=False,indent=1));print(count,'rows in',len(out),'files')
if __name__=='__main__':main(sys.argv[1:])
