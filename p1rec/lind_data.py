"""Build the separate Part 3 Lind. Work on a fresh staging tree. Never restore another recruit's backups."""
from pathlib import Path
import sys,struct,shutil,os,hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path[:0]=[str(ROOT/p) for p in ('','gd','work72','work33','p1rec')]
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell,key
from bird_data import A
from lind_text import bird_answers,write_messages
SRC=ROOT/'out143/04007EF01F8AE000/Mods/romfs'
BK=HERE/'bak_lind'
ST=ROOT/'deliver195/lind-stage'
G=ST/'GameData'
PID='PID_FW_リンド'
NM=PID[4:]
RID='RID_FW_リンド'
PR='PRF_FW_リンド'
LID='LID_FW_リンド'
BASE='SID_FW_帰還の刃'
PLUS=BASE+'＋'
PRE='SID_FW_P_帰還の刃'
CLS='SID_FW_ucls_リンド'
PAD='SID_[e]FW_zz_exclpad'
PAIRS={'タリムーン':(66,1),'セオドラ':(64,1),'カイ':(72,5),'グラディウス':(76,5),'ソレル':(70,1),'ライラー':(74,5)}
changed=[]
def stage(rel):
    dest=ST/rel
    if dest not in changed:
        backup=BK/rel
        if not backup.exists():
            backup.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(SRC/rel,backup)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(backup,dest)
        changed.append(dest)
    return dest
def path(n):return stage('GameData/'+n+'.bin')
def table(f,name):
    s=Schema(f)
    i,=[i for i in s.inst if i['name']==name]
    return i,s.types[i['type']]
def u(f,x):return struct.unpack_from('<H',f.data,x)[0]
def setu(f,x,v):struct.pack_into('<H',f.data,x,v)
def ptr(f,x,text):f.set_ptr(x,('s',text))
def label(f,o,k):
    ptr(f,o+8,k)
    f.labels.append([o,k]);f.labels.sort(key=lambda e:e[0])
def insert(f,name,choose,new=None,at=None,gid=None):
    i,t=table(f,name);b=i['rows'];rs=t['rs'];c=i['count']
    loc=range(b,b+c*rs,rs)
    src,=[o for o in loc if choose(o)]
    if at is None:at=c
    assert 0<at<=c
    if gid is None:gid=max(u(f,o+22) for o in loc)+1
    dst=b+rs*at
    f.insert(dst,rs)
    if src>=dst:src+=rs
    f.data[dst:dst+rs]=f.data[src:src+rs]
    for a,v in list(f.ptr.items()):
        if src<=a<src+rs:
            f.ptr[dst+a-src]=v;f.slot_order.append(dst+a-src)
    if new:label(f,dst,new)
    else:assert dst+8 not in f.ptr
    setu(f,dst+22,gid)
    setu(f,i['at']+(rs if i['at']>=dst else 0)+18,c+1)
    for q in range(at,c+1):setu(f,b+q*rs+16,q)
    return dst
def store(f,n):
    out=f.encode();path(n).write_bytes(out)
    Schema(IsFile(out))
def strings(f,o,items,es=8):
    a=f.append(bytes(len(items)*es))
    for j,v in enumerate(items):ptr(f,a+j*es,v)
    struct.pack_into('<HH',f.data,o,len(items),es)
    f.set_ptr(o+8,('d',a))
LEARN='SID_FW_終祷'
CROWN='SID_FW_再生の天冠'
HIGH='SID_[e]FW_天冠通常'
LOW='SID_[e]FW_ucls_リンド'
JOB='SID_[e]FW_job_ハイエピタフ'
def skills():
    s=SK(path('Skill'));f=s.K
    pad=s.o(PAD);number=u(f,pad+22)
    # Retain the previous four IDs. A priority-zero row separates the learned skill.
    copies=[(CLS,'SID_FW_ucls_ヒョウシ'),(BASE,'SID_活発'),(PLUS,'SID_活発'),
            (PRE,'SID_FW_P_献潮'),(CROWN,'SID_再生の天冠'),(HIGH,'SID_再生の天冠'),
            (LOW,'SID_再生の天冠'),(LEARN,'SID_窮地の回避術')]
    for j,(k,src) in enumerate(copies):
        insert(f,'スキル',lambda o:key(f,o)==src,k,s.i['count']-1+j,number+j)
    setu(f,pad+len(copies)*s.t['rs']+22,number+len(copies))
    s.reload()
    def nums(k,d):
        for j,v in d.items():s.num(k,j,v)
    def ident(k,name,icon):
        s.sptr(k,0,'MSID_FW_'+name);s.sptr(k,2,'MSID_H_FW_'+name)
        s.sptr(k,154,icon);s.strs(k,3,[])
    for j,k in enumerate([BASE,PLUS,PRE]):
        ident(k,'P_ReturnBlade' if k==PRE else 'ReturnBlade','IconRD_159')
        nums(k,{12:j+1,85:0,140:15})
        if k!=PRE:
            a=s.o(k)+s.F[122][3];s.K.ptr.pop(a,None);struct.pack_into('<Q',s.K.data,a,0)
        s.nested(k,31,[['SID_個人スキル無効']]+[[q] for q in [BASE,PLUS,PRE][j+1:]])
    s.sptr(PLUS,1,'MID_Plus');s.sptr(PLUS,2,'MSID_H_FW_ReturnBladePlus')
    a=s.o(PRE)+s.F[39][3]
    b=s.K.target(a+8)[1]
    # The clone shares the value array with its template.
    assert u(s.K,a)==1 and u(s.K,a+2)==2 and u(s.K,b)==50
    s.K.set_ptr(a+8,('d',s.K.append(struct.pack('<H',20))))
    ident(CLS,'UCls_Lin','IconRD_043')
    s.nested(CLS,30,[[JOB]])
    nums(CLS,{23:1012,24:5,25:1014})
    # One visible blood mark. Disjoint conditions avoid rolling twice.
    s.sptr(CROWN,154,'IconBlood_SID_再生の天冠')
    s.nested(CROWN,31,[[JOB]])
    s.strs(CROWN,119,['SID_血印'])
    for k,cmp,roll in [(HIGH,4,1017),(LOW,5,1016)]:
        s.strs(k,119,[]);s.nested(k,30,[[JOB]])
        nums(k,{8:0,140:32775,23:1012,24:cmp,25:1014,26:3,27:roll,28:5,29:1005})
        s.sptr(k,154,'IconBlood_SID_再生の天冠')
    ident(LEARN,'LastRites','IconRD_112')
    s.nested(LEARN,30,[])
    nums(LEARN,{15:170,22:0,23:1013,24:6,25:1012,26:3,61:15,62:0,63:10})
    s.save(path('Skill'))
    # Match the standalone installer's string-pool order on a clean rebuild.
    s=SK(path('Skill'))
    for k in (BASE,PLUS,PRE):s.sptr(k,154,'IconRD_LinBlade')
    s.sptr(CLS,154,'IconRD_LinVigil')
    s.sptr(LEARN,154,'IconRD_LinRites')
    s.save(path('Skill'))
    s=SK(path('Skill'))
    for k,name in json.loads((ROOT/'iconjob/rd/crest_links.json').read_text()).items():
        if s.get(k,154)!=name:s.sptr(k,154,name)
    s.save(path('Skill'))
    return s
def learn(s):
    f=IsFile(path('Growth').read_bytes());i,t=table(f,'技能習得')
    assert t['rs']==72
    def sub(o):
        b=f.target(o+32)[1]
        return range(b,b+u(f,o+18)*72,72)
    headers=range(i['rows'],i['rows']+48*i['count'],48)
    gid=1+max(max([u(f,h+22)]+[u(f,x+22) for x in sub(h)]) for h in headers if u(f,h+18))
    parent=f.find_label('LID_ライラー')
    rows=[]
    for x in sub(parent):
        lv,ty,rk=struct.unpack_from('<BBB',f.data,x+32)
        if lv or ty==5:continue
        assert not u(f,x+56)
        rows.append((lv,ty,rk,f.target(x+40)[1]))
    rows=[(1,0,0,BASE),(20,0,0,LEARN),(35,0,0,PLUS)]+rows
    rows.extend((0,5,r,'SID_'+k) for r,k in [(3,'スライムB'),(3,'バンシーΘ'),(5,'アイスブレード'),(7,'ルナΛ'),(9,'デスΓ'),(11,'トロン')])
    rows.append((100,0,0,PRE))
    n=i['count'];end=i['rows']+48*n
    sample=next(iter(sub(parent)))
    f.insert(end,48);f.data[end:end+48]=f.data[parent:parent+48]
    label(f,end,LID);struct.pack_into('<4H',f.data,end+16,n,len(rows),0,gid)
    b=f.append(bytes(len(rows)*72));f.set_ptr(end+32,('d',b))
    if sample>=end:sample+=48
    for j,(lv,ty,rk,k) in enumerate(rows):
        assert k in s.rows,k
        o=b+j*72;f.data[o:o+72]=f.data[sample:sample+72]
        ptr(f,o+8,LID);struct.pack_into('<4H',f.data,o+16,j,1,1,gid+1+j)
        struct.pack_into('<BBB',f.data,o+32,lv,ty,rk);ptr(f,o+40,k)
        struct.pack_into('<HH',f.data,o+56,0,8);struct.pack_into('<Q',f.data,o+64,0)
    setu(f,i['at']+(48 if i['at']>=end else 0)+18,n+1)
    store(f,'Growth')
def person(s):
    p=SK(path('Person'))
    assert not any(p.get(k,2)==92 for k in p.rows if k)
    p.clone('PID_リンド',PID)
    for j,v in {2:92,3:39,6:1,33:1,85:2,109:9,114:9,118:7,135:545}.items():p.num(PID,j,v)
    vanilla=SK(ROOT/'gd/x/GameData/Person.bin')
    for j in range(87,96):p.num(PID,j,vanilla.get('PID_リンド',j)+10)
    for j in range(98,107):p.num(PID,j,255)
    for j,v in {7:'JID_ハイエピタフ',20:RID,21:PR}.items():p.sptr(PID,j,v)
    p.strs(PID,11,['IID_邪剣エンジュラ','IID_魔導の杖'])
    p.strs(PID,12,['LID_汎用',LID])
    forced=['SID_冥府値',CROWN,'SID_血印持ち',CLS,HIGH,LOW]
    assert all(v in s.rows for v in forced)
    p.strs(PID,13,forced);p.strs(PID,14,[PAD])
    p.save(path('Person'))
    t=SK(path('Profile'));t.clone('PRF_リンド',PR)
    for j,v in {1:PR,6:'MPID_Lindo',7:'MID_Roster_Position_Lin_001',8:'MID_ScoutInfo_Characteristic_Lin',9:'MID_FT_CharacterHelp_Lin',12:'MID_Roster_Hobby_Lin_001',13:'MID_Roster_Like_Lin_001',14:'MID_Roster_Dislike_Lin_001',15:'Lin'}.items():t.sptr(PR,j,v)
    t.strs(PR,11,[f'MID_Roster_Career_Lin_{q:03}' for q in range(1,6)])
    for j,v in {16:2,17:1,18:1,19:0,20:2,21:2,22:1,31:0,32:2,34:2}.items():t.num(PR,j,v)
    for j,v in {40:['IID_旅の老師の口伝録'],41:['IID_甘いお菓子の小箱'],42:['本','鍛錬'],43:['甘味']}.items():t.strs(PR,j,v)
    t.save(path('Profile'))

def bonds():
    r=SK(path('Reliance'));ks=list(r.rows);assert len(ks)==89
    old=[[int(x,16) for x in r.get(k,0)] for k in ks]
    assert all(len(v)==89 for v in old)
    r.clone('RID_ライラー',RID)
    for k,v in zip(ks+[RID],old+[[0]*89]):
        v=v+[0 if k==RID else 3 if k[4:] in PAIRS else 1]
        a=r.o(k)+r.F[0][3]
        struct.pack_into('<HH',r.K.data,a,90,1)
        r.K.set_ptr(a+8,('d',r.K.append(bytes(v))))
    f=r.K
    for partner,(off,value) in PAIRS.items():
        i,t=table(f,'特殊支援');b=i['rows'];assert t['rs']==88
        pid='PID_'+('FW_' if partner=='ライラー' else '')+partner
        existing=[q for q in range(i['count']) if f.target(b+88*q+32)[1]==pid]
        j=existing[-1]+1 if existing else i['count']
        a=insert(f,'特殊支援',lambda x:x==b+88*(j-1),at=j)
        ptr(f,a+32,pid);ptr(f,a+48,PID)
        f.data[a+64:a+83]=bytes(19);setu(f,a+off,value)
    i,t=table(f,'スカウト');b=i['rows'];rs=t['rs']
    a=next(x for x in range(b,b+i['count']*rs,rs) if key(f,x)=='PID_FW_ライラー')
    o=insert(f,'スカウト',lambda x:x==a+8*rs,PID)
    assert f.data[o+32]==9 and f.data[o+36]&1
    # Preserve Lyrah's route 9 lists. Both fixed and roaming placement gate NG+.
    assert not u(f,o+40) and not u(f,o+56)
    store(f,'Reliance')
def lind_location(f):
    i,t=table(f,'状況')
    rs=t['rs']
    rows=range(i['rows'],i['rows']+i['count']*rs,rs)
    def values(o):return [cell(f,o,a) for a in t['fields']]
    solel,=[o for o in rows if key(f,o)=='PID_ソレル']
    lind,=[o for o in rows if key(f,o)==PID]
    expected=[[['3部']],1454,1,1,0,'帝都ダグシオン',None,None]
    group=[]
    for o in range(solel+rs,rows.stop,rs):
        if key(f,o):break
        if values(o)==expected:group.append(o)
    source,=group
    if lind+rs==rows.stop or key(f,lind+rs):
        insert(f,'状況',lambda x:x==source,at=(lind-i['rows'])//rs+1)
    assert key(f,lind+rs) is None and values(lind+rs)==expected

def life():
    for nm,section,lab in [('FacilityScene','施設_キャラ反応','キャラ反応_'+NM),('Facility','止まり木質問','PCHQ_'+NM),('Ending','後日談_表示順',None),('Situation','状況',PID)]:
        f=IsFile(path(nm).read_bytes());i,t=table(f,section)
        if nm=='Situation':
            insert(f,section,lambda x:key(f,x)=='PID_FW_ライラー',PID)
            lind_location(f)
        else:
            def lyr(x):return x+32 in f.ptr and f.target(x+32)[1]=='PID_FW_ライラー'
            pos=None
            if nm=='Ending':pos=1+next(q for q in range(i['count']) if lyr(i['rows']+q*t['rs']))
            o=insert(f,section,lyr,lab,pos)
            ptr(f,o+32,PID)
            if nm=='Facility':
                for j,ans in enumerate(bird_answers):ptr(f,o+t['fields'][j+2][3],A[ans])
        store(f,nm)
    f=IsFile(path('Variable').read_bytes());i,t=table(f,'変数')
    seq=[u(f,i['rows']+q*t['rs']+22) for q in range(i['count'])]
    assert 1361 not in seq
    o=insert(f,'変数',lambda x:u(f,x+22)==1360,at=seq.index(1360)+1,gid=1361)
    ptr(f,o+32,'ファストトラベル_'+NM)
    outer=f.append(bytes(16));strings(f,outer,['面識_'+NM]);f.set_ptr(o+88,('d',outer))
    from command_state import ensure_state
    path('Variable').write_bytes(ensure_state(f.encode(),[PID]))
def allow():
    f=IsFile(path('Timeline_Com').read_bytes())
    h=f.find_label('メインスカウト許可');n=u(f,h+18);b=f.target(h+32)[1];rs=216
    def rows(h):
        start=f.target(h+32)[1]
        return [start+rs*q for q in range(u(f,h+18))]
    ls=rows(h)
    src,=[x for x in ls if f.target(f.target(x+48)[1])[1]=='FW_ライラー']
    maxid=max(u(f,x+22) for a,k in f.labels if a+32 in f.ptr and f.ptr[a+32][0]=='d' and u(f,a+18) and f.target(a+32)[1]+rs*u(f,a+18)<=len(f.data) for x in rows(a))
    top=f.append(bytes(rs*(n+1)))
    for j,x in enumerate(ls+[src]):
        y=top+j*rs
        f.data[y:y+rs]=f.data[x:x+rs]
        for z in range(0,rs,8):
            if x+z in f.ptr:f.ptr[y+z]=f.ptr[x+z];f.slot_order.append(y+z)
    setu(f,y+16,n);setu(f,y+22,maxid+1);strings(f,y+40,[NM])
    setu(f,h+18,n+1);f.set_ptr(h+32,('d',top));store(f,'Timeline_Com')
def hub():
    ns={}
    src=(HERE/'build_hub2.py').read_text().split('log=[]')[0]
    exec(src,ns)
    f=ns['F']=IsFile(path('HubDispos/Hub_000').read_bytes())
    rs,slots=ns['CH'];g='キャラ_A1_3部'
    pos=(79.9,39.,48.5,18.)
    import math
    for group,size,offset in [(x,rs,80) for x in ('キャラ_A1_3部','キャラXXX_A1_3部','キャラISM_A1_3部')]+[('ロケータ_A1_V自由行動_3部',ns['LC'][0],56)]:
        _,c,b=ns['grp'](group)
        dist=min(math.dist(pos[:3],struct.unpack_from('<3f',f.data,b+j*size+offset)) for j in range(c))
        print('clearance',group,round(dist,2));assert dist>2
    src,=ns['find_rows']('キャラ_A1_1部',rs,'ライラー_FW')
    o=ns['append_row'](g,rs,src)
    ptr(f,o+8,g);ptr(f,o+32,PID);ptr(f,o+40,'リンド_FW3')
    struct.pack_into('<4f',f.data,o+80,*pos)
    # Three predicates only. FW_周回 already checks both boons. Slot four starts actions.
    ns['set_scripts'](o,slots,[('フラグチェック',['FW_周回']),('!キャラ配置済',[NM]),('自由行動',[]),('月会話',[])])
    store(f,'HubDispos/Hub_000')
def build():
    s=skills();learn(s);person(s);bonds();life();allow();hub()
    write_messages(stage)
    hashes={}
    for p in changed:
        rel=p.relative_to(ST);src=SRC/rel
        prior=HERE/'bak_lind2'/rel
        allowed=[p,BK/rel,prior]
        if rel==Path('GameData/Skill.bin'):allowed.append(HERE/'bak_lindicons/Skill.bin')
        assert any(q.exists() and src.read_bytes()==q.read_bytes() for q in allowed),('changed since backup',rel)
        hashes[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
    manifest=ST/'manifest.json'
    previous=json.loads(manifest.read_text()) if manifest.exists() else {}
    manifest.write_text(json.dumps(hashes,indent=2,sort_keys=True))
    if sys.argv[1:]==['--apply']:
        assert hashes==previous,'repeat first and check differences'
        for p in changed:
            src=SRC/p.relative_to(ST)
            tmp=src.with_suffix('.lindtmp');shutil.copyfile(p,tmp);os.replace(tmp,src)
    print(len(changed),'files', 'stable' if hashes==previous else 'staged')
if __name__=='__main__':build()
