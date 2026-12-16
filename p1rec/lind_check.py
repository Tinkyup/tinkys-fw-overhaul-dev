"""Lind integration audit. Run on the source or pass a packaged romfs path."""
from lind_data import *
from lind_text import attr,skill
import msbtx,re
base=Path(sys.argv[1]) if len(sys.argv)>1 else SRC
g=base/'GameData'
def get(n):return IsFile((g/(n+'.bin')).read_bytes())
def zeros(n,k):return [n.get(k,j) for j in range(len(n.F))]
def assert_unchanged(n,exceptions=()):
    t=SK(g/(n+'.bin'));old=SK(BK/'GameData'/(n+'.bin'))
    for k in old.rows:
        if k and k not in exceptions:
            actual,expected=zeros(t,k),zeros(old,k)
            if base!=SRC and n=='Person':
                # package.sh appends the alternate outfit list after a repeated first entry.
                for j in (8,9):
                    if actual[j]!=expected[j]:
                        assert expected[j] and actual[j][len(expected[j])]==expected[j][0]
                        actual[j]=actual[j][:len(expected[j])]
            assert actual==expected,(n,k)
    return t
p=assert_unchanged('Person')
pr=assert_unchanged('Profile')
s=assert_unchanged('Skill')
assert [k for k in p.rows if k and p.get(k,2)==92]==[PID]
assert p.get(PID,20)==RID and p.get(PID,21)==PR and pr.get(PR,15)=='Lin'
assert p.get(PID,137)=='AID_リンド' and not p.get(PID,136)
assert p.get(PID,7)=='JID_ハイエピタフ' and p.get(PID,33)==1 and p.get(PID,109)==9
item=SK(g/'Item.bin')
assert all(k in item.rows for k in p.get(PID,11)+pr.get(PR,40)+pr.get(PR,41))
assert item.get(p.get(PID,11)[0],24)<=p.get(PID,109)
jobs=SK(g/'Job.bin')
assert {k for k in jobs.rows if k and s.get(CLS,30)[0][0] in jobs.get(k,14)}=={'JID_ハイエピタフ','JID_ハイエピタフ下馬'}
assert all('SID_FW_双持' in jobs.get(k,19) for k in ['JID_ハイエピタフ','JID_ハイエピタフ下馬'])
assert all(k in s.rows for k in p.get(PID,13))
assert 'SID_再生の天冠' in p.get(PID,13) and CLS in p.get(PID,13)
numbers=[u(s.K,s.o(k)+22) for k in [CLS,BASE,PLUS,PRE,PAD]]
assert numbers==list(range(numbers[0],numbers[0]+5))
assert all([PRE] in s.get(k,31) for k in (BASE,PLUS))
f=get('Growth');o=f.find_label(LID);b=f.target(o+32)[1]
lessons=[(f.data[x+32],f.data[x+33],f.data[x+34],f.target(x+40)[1]) for x in range(b,b+u(f,o+18)*72,72)]
assert [(l,k) for l,t,r,k in lessons if l]==[(20,BASE),(35,PLUS),(100,PRE)]
assert all(k in s.rows for l,t,r,k in lessons)
assert sum(t==5 and r<=p.get(PID,114) and s.get(k,124) in item.rows for l,t,r,k in lessons)>=4
def entries(n,section):
    f=get(n);i,t=table(f,section)
    for j in range(i['count']):
        o=i['rows']+j*t['rs']
        yield f,o,[cell(f,o,a) for a in t['fields']]
rr=SK(g/'Reliance.bin')
assert len(rr.rows)==90 and list(rr.rows)[-1]==RID
assert all(len(rr.get(k,0))==90 for k in rr.rows)
assert len([r for f,o,r in entries('Reliance','特殊支援') if PID in r])==6
cur=None;offer=[]
for f,o,r in entries('Reliance','スカウト'):
    cur=key(f,o) or cur
    if cur==PID:offer.append(r[:7])
assert offer==[[9,1,1,1,['FW_周回'],['FW_非周回'],0]],offer
for name,section in [('FacilityScene','施設_キャラ反応'),('Facility','止まり木質問'),('Ending','後日談_表示順')]:
    row,=[r for f,o,r in entries(name,section) if r[0]==PID]
    if name=='Facility':assert row[2:12]==[A[a] for a in bird_answers]
assert get('Situation').find_label(PID)
assert [r[7] for f,o,r in entries('Variable','変数') if r[0]=='ファストトラベル_'+NM]==[[['面識_'+NM]]]
f=get('Timeline_Com');h=f.find_label('メインスカウト許可');b=f.target(h+32)[1]
assert sum(f.target(f.target(b+i*216+48)[1])[1]==NM for i in range(u(f,h+18)))==1
ns={};exec((HERE/'build_hub2.py').read_text().split('log=[]')[0],ns)
f=ns['F']=get('HubDispos/Hub_000')
rs,slots=ns['CH']
o,=ns['find_rows']('キャラ_A1_3部',rs,PID)
assert ns['get_scripts'](o,slots)==[('フラグチェック',['FW_周回']),('!フラグチェック',['FW_非周回']),('!加入中',[NM]),('!キャラ配置済',[NM]),('自由行動',[]),('月会話',[])]
assert [x for x,(kind,v) in f.ptr.items() if kind=='s' and f.pstr(v)==PID]==[o+32]
print('Original people, profiles, skills, new equipment, class, progression, supports, hub and scout gate OK')
voices=set()
for lang in ('CNzh','USen'):
    labels=set()
    for original in (BK/'Msg'/lang).glob('*.msbt.zst'):
        file=base/'Msg'/lang/original.name
        a,_=msbtx.load(str(original));b,_=msbtx.load(str(file))
        if base!=SRC and lang=='USen':assert (base/'Msg/EUen'/file.name).read_bytes()==file.read_bytes()
        assert set(a.labels)<=set(b.labels)
        for k,i in a.labels.items():
            if k=='MID_FT_CharacterHelp_Lin':continue
            j=b.labels[k]
            assert a.texts[i]==b.texts[j],k
            if k in ('MID_DIE_Lin0_01','MID_RETREAT_Lin0_01'):
                assert attr(b,j,3)==NM;continue
            if a.atr:
                assert all(attr(a,i,z)==attr(b,j,z) for z in range(len(a.atr_pos))),k
        for k in set(b.labels)-set(a.labels):
            j=b.labels[k];labels.add(k)
            assert b.texts[j].split(b'\0')[0],k
            if b.atr:
                attrs=[attr(b,j,z) for z in range(len(b.atr_pos))]
                assert not any('ライラー' in v or 'Lyr' in v for v in attrs),k
                if attrs[3]:
                    assert attrs[3]==NM and not any(attrs[14:16]),k
                    if not k.startswith('MID_LGA_'):
                        num=b.atr_recs[j][53];assert 1<=num<=40,(k,num);voices.add(num)
    assert set(skill)<=labels
    print(lang,len(labels),'new labels, existing text and speakers checked')
v=Path('/mnt/user-data/uploads/131072/romfs/Sound')
if v.exists():
    raw=msbtx.raw(str(v/'Data/Voice/data_sound_V_System_151-175.elf.zst'))
    for q in voices:
        assert f'V_PTV_Lin0_{q:02}'.encode() in raw
        for lang in ['EN','JP']:
            for folder in (v/f'stream/V_{lang}/V/{lang}/PTV/Lin0',v/f'lipsync/V/{lang}/PTV/Lin0'):
                assert any(p.stat().st_size for p in folder.glob(f'*_{q:02}.*')),(folder,q)
    print('Lin0 cues, English and Japanese audio and lipsync verified',sorted(voices))
