"""Audit recruitable units against the areas every regular recruit has. Read-only.

python3 native12/unit_audit.py --van DIR[,DIR..] --mod DIR [--sound DIR,..] [--units Lin,Nom] [--csv out.csv]

--van    romfs folders of the game, oldest first (131072 update, then 1.2). Later folders replace earlier files.
--mod    romfs folder of the mod (a stage or the installed Mods/romfs)
--sound  romfs folders to look for voice files in (mod, 1.2, update, base). Slow on a Windows mount.
         Without it, voice files are not checked, only the names in the mod's voice index.
A gap is reported when a regular recruit has the item and the unit does not. The checklist is NEW_UNIT_CHECKLIST.md.
"""
import sys,os,re,glob,struct,argparse,collections,csv
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[root+'/gd',root]
from dump import load,key,cell
import msbtx
def short(n): return re.sub(r'_P\d(?=\.bin)','',n)
class Tree:
    """GameData and Msg files of one build. _P0/_P1/_P2 tables count as part of the main table."""
    def __init__(s,roots):
        s.g,s.m={},{}
        for r in roots:
            for p in glob.glob(r+'/GameData/**/*.bin',recursive=True): s.g[os.path.relpath(p,r+'/GameData')]=p
            for lang in('USen','EUen','CNzh'):
                for p in glob.glob(r+'/Msg/%s/*.msbt.zst'%lang): s.m[lang,os.path.basename(p)[:-9]]=p
        s.c={}
    def strings(s,name):
        if name not in s.c:
            o=set()
            for n,p in s.g.items():
                if short(n)==name or (name.endswith('/') and n.startswith(name)):
                    for t in re.split(rb'[\x00-\x1f]+',open(p,'rb').read()):
                        try: o.add(t.decode())
                        except UnicodeDecodeError: pass
            s.c[name]=o
        return s.c[name]
    def rows(s,name,table):
        for n,p in s.g.items():
            if short(n)!=name: continue
            f,S=load(p)
            for i in S.inst:
                if i['name']!=table: continue
                t=S.types[i['type']]
                for r in range(i['count']):
                    o=i['rows']+r*t['rs']; k=key(f,o)
                    yield (k if isinstance(k,str) else ''),f,o,{x[0].split('\n')[0]:x for x in t['fields']},t['fields']
    def msg(s,lang,name):
        if (lang,name) not in s.c: s.c[lang,name]=msbtx.Msbt(msbtx.raw(s.m[lang,name]))
        return s.c[lang,name]
def attr(m,r,j):
    off=int.from_bytes(r[j:j+4],'little')-(8+len(m.atr_recs)*m.atr_es)
    return m.atr_tail[off:m.atr_tail.index(0,off)].decode('utf-8','replace') if 0<=off<len(m.atr_tail) else ''
def index(path):
    raw=open(path,'rb').read(); inv=bytes(range(255,-1,-1))
    f=[x.translate(inv).decode('utf-8','replace') for x in raw[1:-4].split(b'\0')[:-1]]
    return dict(zip(f[::3],f[1::3]))

def learned(T,lid):
    """(level, skill) of a 技能習得 list. The rows are 48 bytes and point at 72-byte child rows."""
    f,S=load(T.g['Growth.bin']); b=f.data; g=[x for x in S.inst if x['name']=='技能習得'][0]
    for k in range(g['count']):
        o=g['rows']+k*48
        if key(f,o)!=lid: continue
        n=struct.unpack_from('<H',b,o+18)[0]; q=f.target(o+32)[1]; out=[]
        for j in range(n):
            a=q+72*j; s=f.target(a+40)[1] if a+40 in f.ptr else None
            out.append((b[a+32],key(f,s) if isinstance(s,int) else s))
        return out
    return []

GROWTHS=range(87,96)      # Person columns HP..Cha of the personal growth
OWN_GROWTH={'Fot','Sol','Orp','Mna','Lyr'}      # the game has none for the first three; Maria has game +10 in total, spread differently; Lyrah 500 by the owner (README)
GROWTH_PLUS={'Nom':20}      # accepted by the owner 2026-12-29 ("okay +20 is fine"); everybody else +10
ROSTER={'Mna':'Mra'}      # their Profile row names these labels
LATE={'Nat':4,'Hri':4}      # reach Dagsion in LG_1_M06

def talk_keys(T):
    """voice ids with a 待機会話 row, and the ids that have MID_Gmap_Fix lines linked."""
    s=T.strings('GmapEvent.bin'); fix={m[1] for x in s for m in [re.match(r'MID_Gmap_Fix_\w+?_([A-Z][a-z]{2})_m',x)] if m}
    return fix

TEXT={ # file: label pattern. Every regular recruit has these.
 'Arena_Train':r'MID_SV_ArenaTrain_{I}_m\d\d_01','Bird':r'MID_SV_Bird_{I}_m\d\d_\d\d','Classchange':r'MID_SV_ClassChange_{I}0_\d\d',
 'Die':r'MID_(DIE|RETREAT)_{I}0_01','GiftReaction':r'MID_GiftReaction_\w+_{I}_m\d\d(_\d+)?','Gmap_CaptureAnimal':r'MID_Gmap_CaptureAnimalFailed_{I}_001',
 'Gmap_Explore':r'MID_Gmap_Explore_(GOOD|PERFECT|BAD)_{I}_001','Gmap_Wait':r'MID_Gmap_Fix_Normal_{I}_m\d\d_001','Levelup':r'MID_(Skill_)?LevelUp_((Max|Min)_)?{I}0_\d\d',
 'LikesDislikes':r'MID_\w+_{I}_m\d\d','Meal':r'MID_SV_Meal_{I}_m\d\d_\d\d','Roster':r'MID_Roster_\w+_{I}_\d+','Scout':r'MID_LGV_Scout_{I}_m\d\d_\d+',
 'ScoutInfo':r'MID_ScoutInfo_\w+_{I}','Serve':r'MID_SV_Serve_{I}_m\d\d_\d\d','Stage_Act':r'MID_SV_StageAct_{I}_m\d\d_01','Stage_Watch':r'MID_SV_StageWatch_{I}_m\d\d_01',
 'Thermae':r'MID_SV_Thermae_{I}_m\d\d_\d\d','System_Facility':r'MID_FT_CharacterHelp_{I}','Ending':r'MID_END_Solo_Living_{I}_001'}
MONTHS=['LG_1_M%02d'%i for i in range(2,13)]+['LG_2_M%02d'%i for i in range(1,5)]+['LG_3_M%02d'%i for i in range(2,7)]
VOICED={'Arena_Train','Bird','Classchange','Die','Gmap_CaptureAnimal','Gmap_Explore','Gmap_Wait','Levelup','LikesDislikes','Meal','Serve','Stage_Act','Stage_Watch','Thermae'}
# Not a gap (checked 2026-12-28): growth list, 自動成長適用技能 (empty for game recruits too), MS限定_ flags (no table names them for these units), Recall (list per cutscene).
# Units whose Call / Response is replaced in code by Strategy_Join / Thanks (0x1919DC4, dev log), or whose cues play those clips (Lin).
LINK_SUB='Mar Cla Car Gra Mna Lec Day Sol Lyr Fot Ish Lin Nom'.split()      # Jun, Smi and Kra play their own (link_voice.py OWN)
LINK=['Call','Call_Senior','Response','Response_Senior']
AV='Attack_L Attack_H Attack_LF Attack_HF Critical Damage_L Damage_H Damage_D Dodge Select_A Select_B Select_C WinN WinP Cheer Cheer_Senior Strategy Strategy_Join Strategy_Join_Senior Thanks Thanks_Senior'.split()

def audit(T,pid,code,E,exists,game=None):
    """yield (area, item, gap) for one unit. gap '' means present."""
    jp=pid[4:]; bare=jp.replace('FW_',''); names={jp,bare}
    has=lambda f,*pats:any(p.replace('{N}',n) in T.strings(f) for p in pats for n in names)
    P=[x for x in T.rows('Person.bin','個人') if x[0]==pid][-1]; _,f,o,F,L=P; g=lambda j:cell(f,o,L[j])
    yield 'Data','starting items (Person 初期アイテム)','' if g(11) else 'none'
    lids=[x for x in (g(12) or [])]
    yield 'Data','learnset (Person 技能習得, Growth)','' if lids and all(x in T.strings('Growth.bin') for x in lids) else 'missing'
    sk=[x for l in lids if l!='LID_汎用' for x in learned(T,l)]; forced=g(13) or []; lv={a for a,_ in sk if a}
    gap=[] if 1 in lv or [x for x in forced if not x.startswith(('SID_[e]','SID_FW_ucls')) and x not in('SID_冥府値','SID_血印持ち','SID_汚染無効','SID_バースト無効')] else ['Lv 1']
    gap+=['upgrades'] if len([a for a in lv if 1<a<100])<2 else []; gap+=['Lv 100'] if 100 not in lv else []
    yield 'Data','personal abilities at Lv 1/20/35/100',', '.join(gap)
    v=(game or {}).get(pid.replace('FW_',''))
    if v and code not in OWN_GROWTH:
        d=[g(j)-x for j,x in zip(GROWTHS,v)]      # Myson's Charm stays at the game's 1
        yield 'Data','personal growths (the game\'s +10 in all nine)','' if all(y==GROWTH_PLUS.get(code,10) or x==1 and y==0 for x,y in zip(v,d)) else 'game '+' '.join('%+d'%y for y in d)
    yield 'Data','class ability (SID_FW_ucls_)','' if has('Skill.bin','SID_FW_ucls_{N}') else 'missing'
    pr=next((x for x in T.rows('Profile.bin','プロフィール') if x[0]==g(21)),None)
    if pr:
        v=lambda n:cell(pr[1],pr[2],pr[3][n])
        for n,t in(('月','birthday'),('身長(cm)','height'),('年','career years'),('目上対象','senior list'),('スカウト紹介文','scout intro'),('ファストトラベル紹介文','fast-travel help'),('施設会話用識別子','facility id')):
            yield 'Profile',t+' (%s)'%n,'' if v(n) else 'empty'
    else: yield 'Profile','row (PRF_)','missing'
    for t,fl,pats in(('support list (支援一覧)','Reliance.bin',['RID_{N}','RID_FW_{N}']),('fast travel (ファストトラベル_)','Variable.bin',['ファストトラベル_{N}','ファストトラベル_FW_{N}']),
        ('met flag (面識_)','Variable.bin',['面識_{N}','面識_FW_{N}']),('deployment flag (PID_x_D)','Variable.bin',['PID_{N}_D','PID_FW_{N}_D']),('roam flag (PID_x_R)','Variable.bin',['PID_{N}_R','PID_FW_{N}_R']),
        ('title demo (JobIntro)','JobIntro.bin',['PID_{N}','PID_FW_{N}']),
        ('hub placement (HubDispos)','HubDispos/',['PID_{N}','PID_FW_{N}']),('whereabouts (Situation)','Situation.bin',['PID_{N}','PID_FW_{N}','{N}']),('ending row (Ending)','Ending.bin',['PID_{N}','PID_FW_{N}']),
        ('perch questions (止まり木質問)','Facility.bin',['PCHQ_{N}','PCHQ_FW_{N}']),('facility reactions (施設_キャラ反応)','FacilityScene.bin',['キャラ反応_{N}','キャラ反応_FW_{N}']),
        ('join tip (Tutorial TIPS)','Tutorial.bin',['加入_{N}','加入_FW_{N}'])):
        pats=[p for p in pats if 'FW_' not in p or bare!=jp]
        if fl in('Situation.bin','Ending.bin','Recall.bin','HubDispos/') and bare!=jp: pats=[p for p in pats if 'FW_' in p]
        yield 'Data',t,'' if has(fl,*pats) else 'missing'
    pairs=set()
    for _,f2,o2,F2,_ in T.rows('Reliance.bin','特殊支援'):
        a,b=cell(f2,o2,F2['対象１']),cell(f2,o2,F2['対象２'])
        if pid in(a,b): pairs.add(b if a==pid else a)
    yield 'Data','support bonuses (特殊支援)','' if len(pairs)>=5 else '%d (regular recruits have 5 or more)'%len(pairs)
    yield 'World map','waiting lines linked (GmapEvent 待機会話)','' if code in talk_keys(T) else 'not linked'
    for lang in('USen','EUen','CNzh'):
        if (lang,'Scout') not in T.m: continue
        miss=[]
        for fn,p in TEXT.items():
            if (lang,fn) not in T.m: continue
            q=re.compile(p.replace('{I}',ROSTER.get(code,code) if fn=='Roster' else code)+'$')
            if not any(q.match(l) for l in T.msg(lang,fn).labels): miss.append(fn)
        miss+=[fn for fn in MONTHS[LATE.get(code,0):] if (lang,fn) in T.m and not any(('_%s_m01_001'%code) in l for l in T.msg(lang,fn).labels)]
        yield 'Text',lang,', '.join(miss)
    PTV={int(k[-2:]) for k in E if k.startswith('V_EN_PTV_%s0_'%code) and k[-2:].isdigit() and (not exists or exists(E[k]))}; lost=collections.Counter()
    dead=collections.Counter(); none=collections.Counter()
    for fn in VOICED:
        m=T.msg('USen',fn); q=re.compile(TEXT[fn].replace('{I}',code)+'$') if fn!='Gmap_Wait' else re.compile(r'MID_Gmap_\w+_%s_m\d\d_001$'%code)
        for l,i in m.labels.items():
            if not q.match(l) or l.startswith(('MID_Gifts',)): continue
            r=m.atr_recs[i]; ref=attr(m,r,65); own='V_EN_'+l in E
            if ref: continue
            if own and exists and not exists(E['V_EN_'+l]): dead[fn]+=1
            elif not own and 0<r[53]<=40 and r[53] not in PTV: lost[fn]+=1
            elif not own and not r[53] and not re.match('MID_(Strengths|Likes|Dislikes)',l): none[fn]+=1
    yield 'Voice','lines whose own voice file does not exist',', '.join('%s %d'%x for x in sorted(dead.items())) if exists else 'not checked'
    yield 'Voice','lines with no voice at all',', '.join('%s %d'%x for x in sorted(none.items()))
    def clips(c): return [k for k in E if re.match(r'V_EN_AV_%s0_%s_\d+$'%(code,c),k) and (not exists or exists(E[k]))]
    a=[c for c in AV if not clips(c)]
    yield 'Voice','battle clips (V_AV_)','all missing' if len(a)==len(AV) else ', '.join(a)
    yield 'Voice','dungeon assist clips (Call / Response)',', '.join(c for c in LINK if not clips(c) and not (c=='Call_Senior' and clips('Call'))) if code not in LINK_SUB or not clips('Strategy_Join') else ''
    yield 'Voice','lines naming a reaction clip the unit lacks (V_PTV_)',', '.join('%s %d'%x for x in sorted(lost.items()))

def main():
    a=argparse.ArgumentParser(); a.add_argument('--van',required=True); a.add_argument('--mod',required=True); a.add_argument('--sound'); a.add_argument('--missing',help='file with voice names known to have no file'); a.add_argument('--units'); a.add_argument('--csv')
    a=a.parse_args(); T=Tree(a.van.split(',')+[a.mod]); E=index(a.mod+'/Sound/V_EN.bin'); exists=None
    if a.sound:
        R=a.sound.split(','); C={}
        def exists(p):
            if p not in C: C[p]=any(os.path.exists(r+'/Sound/'+p) for r in R)
            return C[p]
    elif a.missing:
        M=set(open(a.missing).read().split()); exists=lambda p:os.path.basename(p)[:-5] not in M
    want=a.units.split(',') if a.units else None; out=[]
    game={x[0]:[cell(x[1],x[2],x[4][j]) for j in GROWTHS] for x in Tree(a.van.split(',')).rows('Person.bin','個人')}
    P={x[0]:x for x in T.rows('Person.bin','個人')} # an overlay row replaces the main row
    for k,f,o,F,L in P.values():
        code=cell(f,o,L[1]); sn=cell(f,o,L[2])
        if not k.startswith('PID_') or not cell(f,o,L[20]) or not sn: continue
        if want: 
            if code not in want: continue
        elif sn not in(40,41,*range(65,71),*range(72,94),*range(100,106)): continue
        for area,item,gap in audit(T,k,code,E,exists,game): out.append((code,k,cell(f,o,L[0]),area,item,gap))
    for r in out:
        if r[5]: print(*r,sep=' | ')
    if a.csv:
        with open(a.csv,'w',encoding='utf-8-sig',newline='') as h: w=csv.writer(h); w.writerow('code pid name area item gap'.split()); w.writerows(out)
if __name__=='__main__': main()
