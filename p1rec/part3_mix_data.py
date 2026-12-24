"""Part 3 world map: half full map battles, half encounters, and more enemy types (owner, 2026-12-23: "I would like half
full map battles half dungeon encounters. Also make enemy type more varied"). Gmap.bin only.

How the game decides (native 1.2 code): 0x15795e0 takes a spot, 0x1357320 / 0xaf89a0 lists its 敵勢力_3部 forces (敵勢力 in
Part 1) and one is drawn with equal chance; a listed force counts once per entry. After Part 1 a group is an encounter
unless its force has 強制BMAP (0x88ae00). The base game lists one Part 3 force at nearly every spot, all without it.

FORCES: new 勢力 rows 冥界合戦_* at the end of the table, with 強制BMAP 1 and no メンバー_ショートバトル: Underworld units the game
already has and the Awakened of part3_awakened_data.py (run that first), ten each like the pack's other groups, name MID_Clan_Hell. Copied from 冥界猟兵団, so 撃破救世 10 as well.
SPOTS: every spot with a 敵勢力_3部 list gets four encounter forces (its own first, then others the base game already uses
as Part 3 encounters) and four of the new ones, no flyers in caves (first version: three and three). A duplicate entry (中スポット066) is dropped.
Large units (giant, golem, dragon zombie, sandworm, bear, roc): one per new force, and only in regions where the base
game already has that kind in a full map battle (敵勢力 or 刃鳴り勢力). Giant, sandworm, bear and roc encounters stay in
regions that already have them. Ship decks get no sea beasts (the base game has none there in Part 1).
FLYING DECKS (third version): on the ship maps EC_船上_2 and EC_船上_4 the enemies start over open sea (TID_海, closed to every
移動タイプ but flyers and sea beasts), and the base game sends only flyers there. Those spots get flyers and sea beasts only:
no 冥界合戦_海賊団, and for encounters, which can join a full map battle, the two new forces in JOIN. The base game's own
冥界ルフ団 stays first where it was, wolves included. 冥界合戦_海上飛行団 has no ostrich riders (移動タイプ 7) any more.
SWITCH: padding byte +0x52 of the スポット row = the base game's entry count (they stay first in the list);
native12/part3_mix.py clamps to it while Original Difficulty is on.

argv: [romfs folder] [--backup folder]. Always built from the backup: a table of this version is only checked, one
of an earlier version is replaced."""
import sys,struct,shutil,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'gd')]
from isfile import IsFile
from isschema import Schema
from dump import key,cell

COUNT=0x52   # スポット row padding
BASE=0x21    # 勢力 row padding, pack_switch_gmap_data.py
PRE='冥界合戦_'
EARLIER=('5947b3554fb436c0cd8dfd78a2ab1df99dabcbfc9f3c0ed5ed2f2bd4b16fadea',   # sha256 of the tables of the first and second
         '9ea0893f18bc62fa5bbe9bf6631dff39e8a72480ba48c91b5cde34b5f4fb7241')   # version, installed 2026-12-23
def H(kinds):   # human or skeleton: 'f' = female
    return ['PID_EN_'+('女' if k[0]=='f' else '')+('FW_' if '覚者' in k else '')+'冥界'+k.lstrip('f') for k in kinds.split()]
def B(kinds):return ['PID_EN_第3部_冥界'+k for k in kinds.split()]
ANIMAL,MUMMY='動物確定','マミー高'
FORCES={ # name: (members, 船禁止, 増員1, 増員2)
 '盗賊団':(H('斧盗賊3 f剣盗賊2 弓盗賊2 籠手盗賊2 f斧盗賊1 剣盗賊1 f弓盗賊2 斧盗賊2 f籠手盗賊1 剣盗賊1'),0,ANIMAL,MUMMY),
 '兵士団':(H('歩行兵士3 f手槍兵士2 歩行兵士2 f弓盗賊2 修道士1 f歩行兵士1 手槍兵士2 f歩行兵士2 弓盗賊1 歩行兵士1'),0,ANIMAL,MUMMY),
 '騎兵団':(H('槍騎兵3 f剣騎兵2 斧騎兵2 f槍騎兵2 剣騎兵1 f斧騎兵1 槍騎兵2 f剣騎兵2 斧騎兵1 剣騎兵1'),0,ANIMAL,MUMMY),
 '重装団':(H('重装騎兵3 f重装歩兵2 重装歩兵2 f重装騎兵2 f修道士1 重装歩兵1 f重装歩兵2 重装騎兵2 重装歩兵1 f重装歩兵1'),0,ANIMAL,MUMMY),
 '飛駝団':(H('槍飛駝兵3 f剣飛駝兵2 斧飛駝兵2 f槍飛駝兵2 剣飛駝兵1 f斧飛駝兵1 剣飛駝兵2 f斧飛駝兵2 槍飛駝兵1 f剣飛駝兵1'),0,ANIMAL,MUMMY),
 '飛行団':(H('飛行兵3 f飛行兵3 飛行兵2 f飛行兵3 f飛行兵1 飛行兵1 f槍飛駝兵2 剣飛駝兵2 飛行兵1 f飛行兵2'),0,ANIMAL,MUMMY),
 '格闘団':(H('籠手盗賊3 f籠手盗賊3 籠手盗賊2 f籠手盗賊2 籠手盗賊1 f籠手盗賊1 籠手盗賊2 f籠手盗賊2 籠手盗賊1 f籠手盗賊1'),0,ANIMAL,MUMMY),
 '覚者団':(H('覚者3 f覚者2 覚者2 f覚者2 覚者1 f覚者1 覚者2 f覚者2 覚者1 f覚者1'),0,ANIMAL,MUMMY),
 '戦車団':(H('戦車兵3 f戦車兵2 剣騎兵2 f斧騎兵2 戦車兵1 f戦車兵1 戦車兵2 f剣騎兵2 f戦車兵1 斧騎兵1'),0,ANIMAL,MUMMY),
 '四術師団':(H('炎呪い師3 f氷呪い師2 風呪い師2 f雷呪い師2 f炎呪い師1 氷呪い師1 f風呪い師2 雷呪い師2 f氷呪い師1 炎呪い師1'),0,ANIMAL,MUMMY),
 '剣僧団':(H('剣士3 f僧兵2 剣士2 f剣士2 僧兵1 f僧兵1 僧兵2 f剣士2 剣士1 f僧兵1'),0,ANIMAL,MUMMY),
 '毒使い団':(H('毒剣盗賊3 f毒弓盗賊2 毒剣盗賊2 f毒剣盗賊2 毒弓盗賊1 f毒剣盗賊1 毒弓盗賊2 f毒弓盗賊2 毒剣盗賊1 f毒弓盗賊1'),0,ANIMAL,MUMMY),
 '投擲団':(H('手斧盗賊3 f手槍兵士2 手斧盗賊2 f手斧盗賊2 手槍兵士1 f手斧盗賊1 手槍兵士2 f手槍兵士2 手斧盗賊1 f手槍兵士1'),0,ANIMAL,MUMMY),
 '骸骨団':(H('スケルトン剣歩兵3 スケルトン槍歩兵2 スケルトン弓歩兵2 スケルトン槍歩兵2 スケルトン剣歩兵1 スケルトン弓歩兵1 スケルトン剣歩兵2 スケルトン槍歩兵2 スケルトン弓歩兵1 スケルトン剣歩兵1'),0,ANIMAL,MUMMY),
 '骸骨騎馬団':(H('スケルトン騎馬3 スケルトン駝鳥2 スケルトン騎馬2 スケルトン駝鳥2 スケルトン弓歩兵1 スケルトン騎馬1 スケルトン駝鳥2 スケルトン騎馬2 スケルトン駝鳥1 スケルトン騎馬1'),0,ANIMAL,MUMMY),
 '死竜団':(['PID_EN_ドラゴンゾンビ3']+H('スケルトン槍歩兵2 スケルトン騎馬2 スケルトン弓歩兵2 スケルトン剣歩兵1 スケルトン駝鳥1 スケルトン騎馬2 スケルトン槍歩兵2 スケルトン弓歩兵1 スケルトン剣歩兵1'),0,ANIMAL,MUMMY),
 '狼団':(B('タテジマオオカミ3 タテジマオオカミ2 ワラジムシ2 タテジマオオカミ2 ワラジムシ1 タテジマオオカミ1 タテジマオオカミ2 ワラジムシ2 タテジマオオカミ1 ワラジムシ1'),0,ANIMAL,MUMMY),
 '猛獣団':(B('アトラスベア3 タテジマオオカミ2 ワラジムシ2 タテジマオオカミ2 ワラジムシ1 タテジマオオカミ1 タテジマオオカミ2 ワラジムシ2 タテジマオオカミ1 ワラジムシ1'),0,ANIMAL,MUMMY),
 '昆虫団':(B('ワラジムシ3 サンドバアル2 ワラジムシ2 サンドバアル2 サンドバアル1 ワラジムシ1 サンドバアル2 ワラジムシ2 サンドバアル1 ワラジムシ1'),0,ANIMAL,MUMMY),
 '砂虫団':(B('砂虫3 サンドバアル2 サンドヴィーグル2 サンドバアル2 サンドヴィーグル1 サンドバアル1 サンドバアル2 サンドヴィーグル2 サンドバアル1 サンドヴィーグル1'),0,ANIMAL,MUMMY),
 '鳥獣団':(B('巨鳥ルフ3 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル1 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル1'),1,ANIMAL,MUMMY),
 '巨人団':(B('巨人3 タテジマオオカミ2 サンドバアル2 タテジマオオカミ2 サンドバアル1 タテジマオオカミ1 タテジマオオカミ2 サンドバアル2 タテジマオオカミ1 サンドバアル1'),0,ANIMAL,MUMMY),
 'ゴーレム団':(B('ゴーレム3 ワラジムシ2 サンドバアル2 ワラジムシ2 サンドバアル1 ワラジムシ1 ワラジムシ2 サンドバアル2 ワラジムシ1 サンドバアル1'),0,ANIMAL,MUMMY),
 '海獣団':(B('海獣3 海獣2 海獣2 海獣1 海獣2 海獣1 海獣2 海獣2 海獣1 海獣1'),1,None,MUMMY),
 '海賊団':(H('斧盗賊3 f剣盗賊2 弓盗賊2 斧盗賊2 f弓盗賊1 剣盗賊1 f斧盗賊2 弓盗賊2 剣盗賊1 f斧盗賊1'),0,None,None),
 '海賊投擲団':(H('手斧盗賊3 f剣士2 手槍兵士2 f弓盗賊2 剣士1 f手斧盗賊1 手斧盗賊2 f手槍兵士2 弓盗賊1 剣士1'),0,None,None),
 '海上飛行団':(H('飛行兵3 f飛行兵3 飛行兵2 f飛行兵3 飛行兵1 f飛行兵3 飛行兵2 飛行兵2 飛行兵1 飛行兵1'),0,None,None),
 '海鳥団':(B('サンドヴィーグル3 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル1 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル1'),1,None,MUMMY),
 '海巨鳥団':(B('巨鳥ルフ3 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル1 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル1'),1,None,MUMMY),
 '海魔鳥団':(H('飛行兵3')+B('サンドヴィーグル2')+H('f飛行兵3')+B('サンドヴィーグル2')+H('飛行兵1')+B('サンドヴィーグル1')+H('飛行兵2')+B('サンドヴィーグル2')+H('飛行兵1')+B('サンドヴィーグル1'),1,None,MUMMY)}
def G(kinds):return ['PID_GM_%s_標準_冥界'%k for k in kinds.split()]
JOIN={ # encounter forces for the flying decks, name: (copied from, members, メンバー_ショートバトル)
 '冥界海鳥獣団':('冥界海獣団',B('海獣3 サンドヴィーグル2 海獣2 サンドヴィーグル2 海獣1 サンドヴィーグル1 海獣2 サンドヴィーグル2 海獣1 サンドヴィーグル1'),G('海獣 サンドヴィーグル 海獣 サンドヴィーグル 海獣')),
 '冥界海巨鳥団':('冥界ルフ団',B('巨鳥ルフ3 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル2 サンドヴィーグル2 サンドヴィーグル1 サンドヴィーグル1'),G('巨鳥ルフ サンドヴィーグル サンドヴィーグル サンドヴィーグル サンドヴィーグル'))}
DECKS=('EC_船上_2','EC_船上_4')
REGIONS={ # region: (new full map forces, encounter forces to add)
 'R_アマルテア':('盗賊団 飛駝団 格闘団 狼団 兵士団 飛行団 骸骨団 覚者団 剣僧団 昆虫団','兵 ワラジムシ 剣士 スケルトン歩兵 猟兵 オオカミ 投げ 弓兵 格闘兵 僧兵 斧兵'),
 'R_メリアス':('重装団 飛行団 猛獣団 格闘団 盗賊団 飛駝団 ゴーレム団 覚者団 骸骨騎馬団 剣僧団 骸骨団','重装 スケルトン歩兵 炎魔法 オオカミ 格闘兵 アトラスベア 斧兵 雷魔法 兵'),
 'R_サヴェロン':('飛駝団 毒使い団 格闘団 鳥獣団 剣僧団 飛行団 ゴーレム団 覚者団 盗賊団 猛獣団','毒兵 オオカミ 剣士 風魔法 弓兵 サンドヴィーグル 僧兵 投げ'),
 'R_オーマ':('骸骨騎馬団 飛駝団 巨人団 覚者団 重装団 飛行団 死竜団 格闘団 骸骨団 鳥獣団','上級兵 アトラスベア スケルトン歩兵 雷魔法 ルフ 重装 ワラジムシ 炎魔法'),
 'R_ランバス':('戦車団 飛駝団 猛獣団 格闘団 兵士団 飛行団 巨人団 覚者団 四術師団 昆虫団 盗賊団','投げ ワラジムシ 氷魔法 猟兵 オオカミ 格闘兵 兵 弓兵 僧兵'),
 'R_バシテア':('騎兵団 飛行団 巨人団 格闘団 毒使い団 飛駝団 猛獣団 覚者団 鳥獣団 投擲団','巨人 上級兵 ルフ 斧兵 オオカミ 雷魔法 アトラスベア 毒兵'),
 'R_ブラクシテア':('騎兵団 飛行団 ゴーレム団 覚者団 戦車団 飛駝団 骸骨団 格闘団 重装団 猛獣団 四術師団','上級兵 アトラスベア 重装 スケルトン歩兵 雷魔法 ワラジムシ 僧兵 オオカミ 炎魔法'),
 'R_エレクトラ':('飛駝団 昆虫団 格闘団 騎兵団 猛獣団 飛行団 兵士団 覚者団 骸骨騎馬団 盗賊団','兵 サンドヴィーグル 格闘兵 ルフ 炎魔法 剣士 投げ 弓兵'),
 'R_イデュイア':('四術師団 飛行団 格闘団 鳥獣団 覚者団 飛駝団 死竜団 盗賊団 昆虫団 骸骨団','雷魔法 オオカミ 氷魔法 スケルトン歩兵 上級兵 サンドヴィーグル 炎魔法 風魔法'),
 'R_タレイア':('重装団 飛駝団 死竜団 格闘団 騎兵団 飛行団 巨人団 覚者団 戦車団 四術師団 昆虫団','兵 サンドバアル 氷魔法 スケルトン歩兵 剣士 重装 投げ 風魔法 斧兵 格闘兵'),
 'R_ソリダス':('飛行団 砂虫団 格闘団 四術師団 飛駝団 ゴーレム団 覚者団 骸骨騎馬団 鳥獣団 昆虫団','雷魔法 サンドバアル 剣士 ルフ 風魔法 スケルトン歩兵 投げ サンドヴィーグル 炎魔法 ワラジムシ'),
 'R_カスタリア':('盗賊団 飛行団 死竜団 格闘団 投擲団 猛獣団 飛駝団 毒使い団 覚者団 鳥獣団 骸骨団 昆虫団','猟兵 ワラジムシ 弓兵 スケルトン歩兵 斧兵 ルフ 剣士 アトラスベア 毒兵'),
 'R_ニュシアデス':('砂虫団 飛駝団 格闘団 鳥獣団 四術師団 飛行団 昆虫団 覚者団 骸骨騎馬団','砂虫 上級兵 サンドバアル スケルトン歩兵 サンドヴィーグル 雷魔法 毒兵 投げ'),
 'R_ソロモン古王国':('ゴーレム団 飛行団 骸骨団 覚者団 砂虫団 飛駝団 格闘団 四術師団 骸骨騎馬団 昆虫団','サンドバアル 上級兵 スケルトン歩兵 サンドヴィーグル 炎魔法 ワラジムシ')}
SEA={'R_ダナン海':'斧兵 猟兵 弓兵 兵','R_リル海':'ルフ 斧兵 サンドヴィーグル 猟兵 海獣 弓兵','R_ルシル海':'斧兵 弓兵 猟兵'}
LARGE={'死竜団':'ドラゴンゾンビ','猛獣団':'アトラスベア','砂虫団':'砂虫','鳥獣団':'巨鳥ルフ','海巨鳥団':'巨鳥ルフ','巨人団':'巨人','ゴーレム団':'ゴーレム','海獣団':'海獣'}
FLY={'飛駝団','飛行団','鳥獣団'}   # not in caves
ONLY={'巨人':'巨人','砂虫':'砂虫','アトラスベア':'アトラスベア','ルフ':'ルフ'}   # encounter kinds kept to regions that have them

class Table:
    def __init__(s,raw):s.K=IsFile(raw);s.load()
    def load(s):
        s.S=Schema(s.K);s.i={x['name']:x for x in s.S.inst}
    def fields(s,n):return {f[0]:f for f in s.S.types[s.i[n]['type']]['fields']}
    def rows(s,n):
        i=s.i[n];rs=s.S.types[i['type']]['rs'];return {key(s.K,i['rows']+rs*r):i['rows']+rs*r for r in range(i['count'])}
    def get(s,n,o,f):return cell(s.K,o,s.fields(n)[f])
    def strings(s,a,items,es):
        """array field at a; es 8 = string[], 16 = data[] (as in the game's own rows)"""
        if not items:
            struct.pack_into('<HH',s.K.data,a,0,es);s.K.set_ptr(a+8,None);return
        arr=s.K.append(bytes(es*len(items)))
        for n,x in enumerate(items):s.K.set_ptr(arr+es*n,('s',x))
        struct.pack_into('<HH',s.K.data,a,len(items),es);s.K.set_ptr(a+8,('d',arr))
    def clone(s,n,src,new):
        i=s.i[n];rs=s.S.types[i['type']]['rs'];rows=s.rows(n);assert src in rows and new not in rows
        tmpl=rows[src];last=i['rows']+rs*(i['count']-1);end=last+rs;assert tmpl<end
        line=struct.unpack_from('<H',s.K.data,last+0x16)[0]
        s.K.insert(end,rs);s.K.data[end:end+rs]=s.K.data[tmpl:tmpl+rs]
        for a,v in list(s.K.ptr.items()):
            if tmpl<=a<tmpl+rs:s.K.ptr[end+a-tmpl]=v
        s.K.set_ptr(end+8,('s',new))
        struct.pack_into('<H',s.K.data,end+0x10,i['count']);struct.pack_into('<H',s.K.data,end+0x16,line+1)
        if any(off==tmpl for off,_ in s.K.labels):
            s.K.labels.append([end,new]);s.K.labels.sort(key=lambda l:l[0])
        at=i['at']+(rs if i['at']>=end else 0)
        struct.pack_into('<H',s.K.data,at+0x12,i['count']+1);s.load()

def plan(V):
    """{spot: (base game's encounter forces, added encounter forces, full map forces)} from the base game's table"""
    sp=V.rows('スポット');out={};turn={}
    for k,o in sp.items():
        own=list(dict.fromkeys(V.get('スポット',o,'敵勢力_3部') or []))
        if not own:continue
        region=V.get('スポット',o,'地域');field=V.get('スポット',o,'戦場名');n=turn[region]=turn.get(region,-1)+1
        if region in SEA:
            deck='船上' in field
            full=['海賊団','海鳥団','海上飛行団']+(['海賊投擲団'] if deck or '砦跡' in field else ['海獣団'])
            more=SEA[region].split();step=1
            if field in DECKS:full=['海魔鳥団','海鳥団','海上飛行団','海巨鳥団'];more='海獣 サンドヴィーグル 海鳥獣 海巨鳥'.split()
        else:
            a,b=REGIONS[region];pool=a.split();more=b.split();step=3
            if '洞窟' in field:pool=[f for f in pool if f not in FLY]
            full=['海獣団','海鳥団','盗賊団','海上飛行団'] if '岩礁' in field else [pool[(n*step+j)%len(pool)] for j in range(4)]
        add=[]
        for j in range(len(more)):
            f='冥界'+more[(n*2+j)%len(more)]+'団'
            if f not in own and len(own)+len(add)<4:add.append(f)
        assert len(set(full))==4 and len(own+add)==4,(k,own,add,full)
        out[k]=(own,add,[PRE+f for f in full])
    return out

def build(raw,V):
    T=Table(raw);F=T.fields('勢力');assert F['強制BMAP'][-1]==0x81 and F['種類'][-1]==0x20 and F['名前'][-1]==0x28
    G=T.fields('スポット');assert G['種類_3部'][-1]==0x51 and G['フィールド'][-1]==0x58 and not any(COUNT<=f[-1]<0x58 for f in G.values())
    base=T.rows('スポット')
    assert all(not any(T.K.data[o+0x52:o+0x58]) for o in base.values())
    for name,(members,ship,a1,a2) in FORCES.items():
        new=PRE+name;T.clone('勢力','冥界猟兵団',new);o=T.rows('勢力')[new];d=T.K.data
        assert len(members)==10
        d[o+F['強制BMAP'][-1]]=1;d[o+F['船禁止'][-1]]=ship;d[o+BASE]=6
        T.strings(o+F['メンバー'][-1],members,16);T.strings(o+F['メンバー_ショートバトル'][-1],[],16)
        for f,v in (('増員1',a1),('増員2',a2)):T.K.set_ptr(o+F[f][-1],('s',v) if v else None)
    for name,(src,members,short) in JOIN.items():
        T.clone('勢力',src,name);o=T.rows('勢力')[name];assert len(members)==10 and len(short)==5
        T.strings(o+F['メンバー'][-1],members,16);T.strings(o+F['メンバー_ショートバトル'][-1],short,16)
    sp=T.rows('スポット')
    for k,(own,add,full) in plan(V).items():
        o=sp[k];assert T.get('スポット',o,'敵勢力_3部')==V.get('スポット',V.rows_[k],'敵勢力_3部')
        T.strings(o+G['敵勢力_3部'][-1],own+add+full,8);T.K.data[o+COUNT]=len(own)
    return T.K.encode()

def verify(raw,old,V,romfs):
    N,O=Table(raw),Table(old);P=plan(V)
    person=Table((romfs/'GameData/Person.bin').read_bytes());pp=person.rows('個人')
    for s in O.i:
        a,b=O.i[s],N.i[s];names=[f for f in O.fields(s)]
        ra=O.S.types[a['type']]['rs'];assert ra==N.S.types[b['type']]['rs'] and b['count']==a['count']+(len(FORCES)+len(JOIN) if s=='勢力' else 0),s
        for r in range(a['count']):
            x,y=a['rows']+ra*r,b['rows']+ra*r
            cx,cy=O.S.row_canon(a,x),N.S.row_canon(b,y);k=key(O.K,x)
            assert O.S.canon_bytes(x+8,x+16)==N.S.canon_bytes(y+8,y+16) and O.K.data[x+0x10:x+0x20]==N.K.data[y+0x10:y+0x20]
            diff={f for f in names if cx[f]!=cy[f]}
            assert diff==({'敵勢力_3部'} if s=='スポット' and k in P else set()),(s,k,diff)
            if s=='勢力':assert O.K.data[x+BASE]==N.K.data[y+BASE]
    sp=N.rows('スポット');fo=N.rows('勢力');force={k:N.get('勢力',o,'強制BMAP') for k,o in fo.items()}
    for k,o in sp.items():
        L=N.get('スポット',o,'敵勢力_3部') or []
        assert N.K.data[o+COUNT]==(len(P[k][0]) if k in P else 0)
        if k in P:assert L==P[k][0]+P[k][1]+P[k][2] and [force[x] for x in L]==[0]*4+[1]*4,(k,L)
    for f,(members,ship,_,_) in FORCES.items():
        o=fo[PRE+f];assert N.get('勢力',o,'メンバー')==members and not N.get('勢力',o,'メンバー_ショートバトル') and N.get('勢力',o,'船禁止')==ship
        assert all(m in pp for m in members),(f,[m for m in members if m not in pp])
    for f,(src,members,short) in JOIN.items():
        a,b=O.rows('勢力')[src],fo[f];new={'メンバー':members,'メンバー_ショートバトル':short}
        assert {n:N.get('勢力',b,n) for n in N.fields('勢力')}=={n:O.get('勢力',a,n) for n in O.fields('勢力')}|new and all(m in pp for m in members+short),f
        assert N.K.data[b+BASE]==O.K.data[a+BASE]
    for k,(own,add,_) in P.items():
        for f in own+add:assert N.get('勢力',fo[f],'メンバー_ショートバトル') and N.get('勢力',fo[f],'種類')==1
    # large kinds only where the base game already fights them
    events=Table((root/'gd/x/GameData/GmapEvent.bin').read_bytes());ev=events.rows('地域');vf=V.rows('勢力');vs=V.rows('スポット')
    def seen(region):
        L=list(events.get('地域',ev[region],'刃鳴り勢力') or []);P3=[]
        for k,o in vs.items():
            if V.get('スポット',o,'地域')==region:L+=V.get('スポット',o,'敵勢力') or [];P3+=V.get('スポット',o,'敵勢力_3部') or []
        return ' '.join(m for f in L for m in V.get('勢力',vf[f],'メンバー')),P3
    cache={}
    for k,(own,add,full) in P.items():
        region=V.get('スポット',vs[k],'地域');cache.setdefault(region,seen(region));units,p3=cache[region]
        for f in full:
            kind=LARGE.get(f[len(PRE):]);sea='岩礁' in V.get('スポット',vs[k],'戦場名') or '洞窟' in V.get('スポット',vs[k],'戦場名')
            assert not kind or kind in units or (kind=='海獣' and sea),(k,region,f)
        for f in add:
            hit=[w for w in ONLY if f=='冥界'+w+'団'];assert not hit or f in p3,(k,region,f)
    return P

def main(argv):
    backup=None
    if '--backup' in argv:i=argv.index('--backup');backup=Path(argv[i+1]);argv=argv[:i]+argv[i+2:]
    romfs=Path(argv[0]) if argv else root/'out143/04007EF01F8AE000/Mods/romfs'
    backup=(backup or root/'p1rec/bak_part3mix')/'Gmap.bin';path=romfs/'GameData/Gmap.bin'
    V=Table((root/'gd/x/GameData/Gmap.bin').read_bytes());V.rows_=V.rows('スポット')
    raw=path.read_bytes()
    done=PRE+'盗賊団' in Table(raw).rows('勢力')
    old=backup.read_bytes() if done else raw
    now=build(old,V);P=verify(now,old,V,romfs)
    if done and now!=raw:
        assert hashlib.sha256(raw).hexdigest() in EARLIER,'not a table this script wrote'
        path.write_bytes(now);print('Earlier version replaced')
    elif done:
        print('Already applied, checked against',backup)
    else:
        backup.parent.mkdir(parents=True,exist_ok=True)
        assert not backup.exists() or backup.read_bytes()==raw,'backup differs'
        shutil.copy2(path,backup);path.write_bytes(now)
    import collections
    C=collections.Counter(f for v in P.values() for f in v[0]+v[1]+v[2])
    print('Spots',len(P),'| new full map forces',len(FORCES),'| encounter forces',len({f for v in P.values() for f in v[0]+v[1]}),'(base game',len({f for v in P.values() for f in v[0]}),')')
    print('Entries',dict(C))
if __name__=='__main__':main(sys.argv[1:])
