"""Rider versions of outfits, native 1.2 (owner, 2026-12-24: "Most units with skirts and trains or puffy pants need special rider outfit
adjusted so they don't clip into mount"; "why do these not apply to ALL mounted classes? like flying").

A rider version is a copy of the outfit (blendwork/rider_outfits: recipes.py or CD_xxxy.py, pack.py -> deltas/, from which files() makes the models) with its own AssetTable rows
[AID, 'デフォルト衣装', JID of a mounted class, mounted or dismounted, look, FOOT] -> 体モデル, like CD_045q. A unit that dismounts in battle keeps the rider version, as the class
outfits keep theirs, unless it is one with a riding slit: then its skirt closes (SLIT). In the hub and dungeons (where it keeps its class key), in scenes and in other classes the unit keeps the normal outfit. So it does in dungeon
encounters (owner, 2026-12-26: "in dungeon encounters, units cannot be mounted so do NOT use their rider version outfit"): the game shows every unit there in its dismounted
class (131072 0x6ca010: kinds 6 and 7 of the running part, [[0x220ab10]+0x38]) and gives no place key, not even ダンジョン (CmdBtlUnit, 0xe94a00). A map battle gives BMAP
(1.2: 0x7d5d84, 0x81e970, 0x81ec28, 0x81f81c). The rows ask for BMAP, or mounted for 施設戦闘 (places), even when an encounter retains the mounted class key. The rows
go behind the last row of an outfit copy, because a later matching row wins.

Which units: vanilla Costume.bin bars their own outfit from the mounted classes. The conditions are not written by hand: rows() reads the game's own rows of the outfit
and takes over the look (FWT3 = Part 3, FWALT = the alternate look) and the parts the game hides (CD_100(-A) in map battles, CD_119(-A) with a sword)."""
from tables12 import *
import re
sys.path.insert(0,str(root/'blendwork/rider_outfits'))

HORSE=['JID_'+j for j in '軽騎兵 フォレストナイト バーディンガー カタフラクト トルバドール ハイエピタフ ボウナイト オリハルディア グレートナイト セーレ ヴァルキュリウム ザ・キャバリアー'.split()]
OTHER=['JID_'+j for j in '飛駝兵 騎甲駝兵 カラドリオス 天翼兵 バイヴ・カハ 聖天翼兵 ドラグーン ドラゴンマスター 戦象兵'.split()]   # ostrich, pegasus, wyvern, elephant; nobody sits on the chariot (戦車兵)
MOUNTED=HORSE+OTHER
NAMES={'CD_042y':'CD_042q','CD_005':'CD_z05','CD_031':'CD_z31','CD_100':'CD_z00',   # the first four, installed before the others
    'CD_022y':'CD_022r'}   # CD_022s is CD_022x's
def copy(src):
    """CD_023y -> CD_023s, CD_024 -> CD_w24, CD_107 -> CD_v07, CD_x04 -> CD_u04: as long as the source, and a name that the cape fix (mount_capes.py) can tell apart"""
    if src in NAMES:return NAMES[src]
    n=src[3:]
    return 'CD_'+(n[:3]+'s' if len(n)==4 else {'0':'w','1':'v','x':'u'}[n[0]]+n[1:])
UNITS={'ダンテ':'031 031y','ボナパルテ':'042 042y','スミルノス':'005 005x','クレオブロス':'100','コウカ':'107','アスワン':'113','タリムーン':'020 020y','ティアラ':'025 025y','ジュラ':'002 002x',
    'アナトリア':'024 024y','トロイア':'145','マジーデ':'095','アウロラ':'010 010x','ソフィア':'091 091y','ミュソン':'101','クレール':'006 x06','ミカエラ':'049 049y','オリンピア':'050 050y',
    'ファビオ':'032','ゲイツ':'030','シロッコ':'047 047y','ザーコネ':'094','ヨーカイ':'087','グラディウス':'119','マーズ':'004 x04','バッカニア':'046 046y','サラン':'052 052y','ヌッツォ':'136',
    'シモン':'035 035y','ナジャ':'051 051y','カーラ':'007 x07','ディートリヒ':'019y','エスメラルダ':'033 033y','レダ':'023y','ムウ':'048y','ダイトウ':'053y','ノクチュラ':'090y',
    'マクシム':'028 028y','フィアナ':'037','ヌディーヌ':'093 093y',
    'ウーシュラ':'034 034y','ディエゴ':'038 038y','ニネ':'041','ハルヴィン':'054 054y','ペペ':'089',
    # not barred, but their cloth went into a mount (owner, 2026-12-25: "audit the non restricted units on riding and flying mounts")
    'ソレル':'003','ベルトラン':'018 018y','ピーテル':'026y','トビヤス':'043','リリアン':'044 044y','グザラン':'086','イニオニ':'097y','FW_ライラー':'102 012','イシエト':'103','マーナ':'104 105','シンラ':'106 106x',
    'ヒョウシ':'108','ガンシン':'109','タホウニア':'113w 114','ネイサン':'117','キロイカ':'120','ゼンゼル':'126','ノムヴェデ':'129','ブスファ':'131','ダヤン':'133','バーン・バーン':'135','ビジョウ':'141',
    'ボルボア':'142','リンド':'164','ツルス':'309b',
    # units this mod adds (owner, 2026-12-27: "Design for all added units too like maria Orpheus long etc")
    'ロン':'144','カストール':'348a','クラプカ':'138','チルネシュ':'124','セントリオン':'112','アンナ':'163','チェイエン':'125','フォトナ':'008',
    'オルフェウス':'162','カイ':'017 017y','ウルタンド':'027y','ゴライアス':'029 029y','セテス':'040','ルルディヤー':'036y','イオ':'088 088y',
    # their capes only: shorter
    'セオドラ':'022x 022y','ギルキルス':'115','レヒネル':'143'}
RIDERS={copy('CD_'+b):('CD_'+b,'AID_'+a) for a,l in UNITS.items() for b in l.split()}   # copy: (outfit, unit)
assert len(RIDERS)==sum(len(l.split()) for l in UNITS.values())
# These have a riding bottom designed for them (blendwork/rider_design/designs: the outfit's own upper half over trousers and boots in its own cloth and metal; owner, 2026-12-27) or a riding cape (capelist.py). Both were made to fit
# every mount, so one model does for all mounted classes
DESIGNED=('002 002x 003 004 005 005x 006 007 008 010 010x 012 017 017y 018 018y 019y 020 020y 022x 022y 023y 024 024y 025 025y 026y 027y 028 028y 029 029y 030 031 031y 032 033 033y 034 '
    '034y 035 035y 036y 037 038 038y 040 041 042 042y 043 044 044y 046 046y 047 047y 048y 049 049y 050 050y 051 051y 052 052y 053y 054 054y 086 087 088 088y 089 090y 091 091y 093 093y 094 095 097y 100 101 102 '
    '103 104 105 106 106x 107 108 109 112 113 113w 114 115 117 119 120 124 125 126 129 131 133 135 136 138 141 142 143 144 145 162 163 164 309b 348a x04 x06 x07').split()
# The wings of the ostrich lie along the rider's legs, so a full gown goes through them. These outfits have a second copy, whose cloth is laid round each leg, for the ostrich classes
OSTRICH=['JID_'+j for j in '飛駝兵 騎甲駝兵 カラドリオス'.split()]
GOWNS='005 005x 006 020 020y 025y 026y 028y 030 031 032 033y 048y 050 050y 091 091y 103 106 106x 108 129 142 145 164 309b x04 x07 024y 037 093 010 104 x06 052y 010x 002 042y 049 052 094 100 102 107 113 113w 119 131 135 141 007'.split()
OLD_COPIES=set()   # copies of earlier versions that no row uses any more: route() takes their rows out
def near(new):
    """the ostrich's copy of a rider version: CD_023s -> CD_023t, CD_w24 -> CD_m24, CD_z31 -> CD_l31"""
    return new[:6]+'t' if len(new)==7 else 'CD_'+{'w':'m','v':'n','u':'o','z':'l'}[new[3]]+new[4:]
OLD_COPIES|={near(copy('CD_'+b)) for b in GOWNS if b in DESIGNED};GOWNS=[b for b in GOWNS if b not in DESIGNED]
NEAR={near(copy('CD_'+b)):RIDERS[copy('CD_'+b)] for b in GOWNS}
FULL={copy('CD_'+b):near(copy('CD_'+b)) for b in GOWNS};assert len(NEAR)==len(GOWNS) and not NEAR.keys()&RIDERS.keys()
# The whole skirt or the riding slit. These outfits only give way to a mount (shorter panels, sashes and capes) and look finished on foot too; every other one is a skirt or a robe that is open in
# front, from the pommel down, so that it falls on both sides of a mount. The neck of a horse, a pegasus or the elephant's saddle stands before the opening. On a wyvern, whose neck lies low, and on
# foot one looks into it, and there the outfit itself, closed, drapes well (renders of 2026-12-26: standing, running, attacking): no rider version there
CLOSED='002x 018 018y 022x 023y 034 034y 035y 038 038y 044 044y 047y 049y 053y 054 086 089 117 120 143'.split()
SLIT={copy('CD_'+b) for l in UNITS.values() for b in l.split() if b not in CLOSED};assert len(SLIT)==len(RIDERS)-len(CLOSED)
WYVERN=['JID_'+j for j in 'ドラグーン ドラゴンマスター'.split()]
DRAPED={*SLIT,*(copy('CD_'+b) for b in '038y 143'.split())}-{copy('CD_'+b) for b in DESIGNED}   # on a wyvern the whole outfit: the slit ones without a designed bottom, and two whose shortened sash the saddle came through
# a third copy with the closed skirt for the wyverns: the raised back of their saddle cut through the cloth behind, which is drawn in there
def whole(new):
    """the wyvern's copy of a rider version: CD_024s -> CD_024u, CD_w10 -> CD_p10, CD_z31 -> CD_r31"""
    return new[:6]+'u' if len(new)==7 else 'CD_'+{'w':'p','v':'q','u':'s','z':'r'}[new[3]]+new[4:]
THIRD='010 024y 028 030 031y 035 043 049 050 050y 090y 091 091y'.split()
OLD_COPIES|={whole(copy('CD_'+b)) for b in THIRD if b in DESIGNED};THIRD=[b for b in THIRD if b not in DESIGNED]
WHOLE={whole(copy('CD_'+b)):RIDERS[copy('CD_'+b)] for b in THIRD}
SEAT={copy('CD_'+b):whole(copy('CD_'+b)) for b in THIRD};assert len(WHOLE)==len(THIRD) and SEAT.keys()<=SLIT and not WHOLE.keys()&{*RIDERS,*NEAR}
# no rider version in the hub and dungeons, where the game shows no mount (its own rows [拠点] and [ダンジョン] set 馬モデル null; the class key stays), nor in scenes
FOOT=['!拠点','!ダンジョン','!デモ','!劇場']
# Marna: her second look (FWSW: the switch that swaps her and Maria in Part 3) and her stand-ins keep their own rows; Maria in Part 3 (hidden marker) wears CD_105, as the scenes' Martila does. Castor: the armour is his look in Part 3; the clothes CD_110 are short enough to ride in
LOOKS={'CD_104':[['!FWSW'],['FWSW','!FWT3']],'CD_105':[['AID_マルティラ'],['SID_[e]FW_mk_MariaLook','3部','!FWSW'],['SID_[e]FW_mk_MariaLook','FWSW','FWT3']],'CD_348a':[['3部','!FWSW'],['FWSW','FWT3']]};NOT={'CD_104':['!AID_マルティラ','!SID_[e]FW_mk_MariaLook']}
MAP='BMAP';DUEL='施設戦闘'
def places(row):
    """where a rider body is worn: on a map (BMAP) in both forms of a class, and mounted also in the preview of the class change and exam screens (1.2: 0x1444f74 gives it 施設戦闘). Encounters give no place key, so they get none"""
    if MAP in row:return [row]
    down=any(t.startswith('JID_') and t.endswith('下馬') for t in row)
    if DUEL in row:return [] if down else [row]
    return [row+[MAP]]+([] if down else [row+[DUEL]])
LOOK={'FWT3','!FWT3','FWALT','!FWALT'};HIDE={'BMAP','施設戦闘','弓','剣','!重装移動'}
COPY=re.compile(r'CD_(\d{3}[qrstu]|[zwvulmnopqr]\d\d)( ?\(.*\))?')
TABLE='romfs/GameData/AssetTable.bin'
DELTAS=root/'blendwork/rider_outfits/deltas'
def matches(c,tokens):
    return any(a and all((t[1:] not in tokens) if t[0]=='!' else t in tokens for t in a) for a in c)
def body(T,tokens):
    """体モデル that a unit with these keys gets from [(conditions, body)]: the last matching row"""
    b=None
    for c,m in T:
        if m and matches(c,tokens):b=m
    return b
plain=lambda m:m and re.sub(r' ?\(.*','',m)
def rules(raw):
    f=IsFile(raw);fs=sheet(f,0)[1]['fields'];assert fs[1][:2]==('体モデル','string')
    return [(cell(f,o,fs[0]),cell(f,o,fs[1])) for o in offsets(f,0)]
def jobs():
    """the mounted classes with their dismounted keys, as far as Job.bin has them"""
    d=decode((root/'gd/x/GameData/Job.bin').read_bytes());has=lambda j:j.encode()+b'\0' in d
    assert all(has(j) for j in MOUNTED);return [j+x for j in MOUNTED for x in ('','下馬') if has(j+x)]
def rows(T):
    """[(body, conditions)] in the order they stand in the table; T = rules() of a table, whose rows before the first copy are the game's (and the looks of this mod)"""
    first=next(i for i,(c,m) in enumerate(T) if m and COPY.fullmatch(m) and any('デフォルト衣装' in a for a in c));game=T[:first];J=jobs();out=[]
    for new,(src,aid) in RIDERS.items():
        mine={}
        own=[a for c,m in game if plain(m)==src for a in c if aid in a]
        assert own,(src,aid)
        # Keep the human-only filter installed by stage_eishet and stage_seteth on later rebuilds.
        dragon={'AID_マーズ':'!JID_FW_マーズ竜','AID_セテス':'!JID_セテス竜'}.get(aid,'!JID_イシエト竜_オルヘル')
        exclude=[dragon] if all(dragon in a for a in own) else []
        # the looks in which this outfit is worn: every other look of the unit is kept out
        def worn(look):return plain(body(game,{aid,'デフォルト衣装',MOUNTED[0],*look}))==src
        looks=[l for l in ((),('FWT3',),('FWALT',),('FWT3','FWALT')) if worn(l)];assert looks or src in LOOKS,src
        need=[('' if all(t in l for l in looks) else '!')+t for t in ('FWT3','FWALT') if all(t in l for l in looks) or not any(t in l for l in looks)]
        for l in LOOKS.get(src,()):mine.setdefault(new,[]).extend(w for j in J for w in places([aid,'デフォルト衣装',j,*l,*NOT.get(src,()),*FOOT]))
        for c,m in game:
            if plain(m)!=src or src in LOOKS:continue
            for a in c:
                every=not any(t=='デフォルト衣装' or t.startswith('JID_') or t in ('FWALT','デモ','劇場','拠点') for t in a)   # Rydah before Part 3: this outfit in every class, also with class outfits on
                rest=[t for t in a if t not in (aid,'デフォルト衣装','!デモ','!劇場') and not (t.startswith('!JID_') and t[1:] not in J)];jid=[t for t in rest if t.startswith('JID_')];rest=[t for t in rest if t not in jid]
                if aid not in a or not set(rest)<=LOOK|HIDE or len(jid)>1 or not ('デフォルト衣装' in a or 'FWALT' in a or every):continue
                if any(('!'+t in need) or (t[0]=='!' and t[1:] in need) for t in rest):continue
                base=[aid]+(['デフォルト衣装'] if 'デフォルト衣装' in a else [])
                for j in J if not jid else [j for j in J if j in jid]:
                    where=places(base+[j]+need+[t for t in rest if t not in need]+FOOT+exclude)
                    to=mine.setdefault(new+m[len(src):],[])
                    to+=[w for w in where if w not in to]
        assert mine,src
        for b,c in mine.items():
            if new in SLIT:c=[a for a in c if not any(t.startswith('JID_') and t.endswith('下馬') for t in a)]
            air=[a for a in c if any(j in a or j+'下馬' in a for j in WYVERN)] if new in DRAPED else [];c=[a for a in c if a not in air]
            bird=[a for a in c if any(j in a or j+'下馬' in a for j in OSTRICH)] if new in FULL else []
            for m,l in ((new,[a for a in c if a not in bird]),(FULL.get(new),bird),(SEAT.get(new),air)):
                if m and l:out.append((m+b[len(new):],l))
    return out
def source(src,e):
    """the files an outfit can come from: the mod's own first, then the game's, then older stages (an outfit can change after its rider version was made)"""
    rel=f'romfs/Character/CD/{src[3:]}/{src}.{e}.zst';stage=work/'latest.txt'
    dirs=([work/stage.read_text().strip()/'Mods'] if stage.is_file() else [])+[root/f'out143/{title}/Mods',native,ancestor(rel).parents[4],*sorted(work.glob('*/Mods'))]
    return [d/rel for d in dirs if (d/rel).is_file()]
def files(models=None):
    """{path below Mods: bytes}, made from the outfits in the game's and the mod's files; models: where else to look (tests without the game's files)"""
    import pack
    out={}
    for new,(src,_) in [*RIDERS.items(),*NEAR.items(),*WHOLE.items()]:
        delta=(DELTAS/f'{new}.bfres.delta').read_bytes()
        for e in ('bfres','matb'):
            found=source(src,e)+([p for p in [Path(models)/src[3:]/f'{src}.{e}.zst'] if p.is_file()] if models else [])
            if e=='bfres':found=[p for p in found if hashlib.sha256(decode(p.read_bytes())).digest()==delta[:32]]
            if not found and models:print('no',src,e,'here');continue
            assert found,f'{src}.{e}: the file its rider version was made from is not there'
            a=decode(found[0].read_bytes())
            out[f'romfs/Character/CD/{new[3:]}/{new}.{e}.zst']=zstandard.ZstdCompressor(level=9).compress(pack.unpack(a,delta) if e=='bfres' else pack.matb(a,src,new))
    return out
def without(raw,gone):
    """the table without the rows of these bodies; everything else keeps its value and its place"""
    at=[r for r,(c,m) in enumerate(rules(raw)) if plain(m) in gone]
    if not at:return raw
    src=IsFile(raw);f=IsFile(raw);i,t=sheet(f,0);n=t['rs'];lo=i['rows'];hi=lo+n*i['count'];out=set(at);keep=[r for r in range(i['count']) if r not in out];to={r:k for k,r in enumerate(keep)}
    assert not any(lo<=l[0]<hi and (l[0]-lo)//n in out for l in f.labels) and [p for p,(k,x) in f.ptr.items() if k=='d' and lo<=x<hi]==[i['at']+40]
    mine={p:v for p,v in f.ptr.items() if lo<=p<hi};body_=b''.join(bytes(f.data[lo+n*r:lo+n*r+n]) for r in keep)
    for p in mine:f.set_ptr(p,None)
    f.data[lo:hi]=body_+bytes(hi-lo-len(body_))
    for p,v in mine.items():
        r,o=divmod(p-lo,n)
        if r in to:f.ptr[lo+n*to[r]+o]=v
    for l in f.labels:
        if lo<=l[0]<hi:r,o=divmod(l[0]-lo,n);l[0]=lo+n*to[r]+o
    for k in range(len(keep)):struct.pack_into('<H',f.data,lo+n*k+0x10,k)   # a row knows its own position
    struct.pack_into('<H',f.data,i['at']+18,len(keep));out_=f.encode();test=IsFile(out_);was=values(src,0)
    assert values(test,0)==[was[r] for r in keep]
    for j in range(1,5):assert values(test,j)==values(src,j)
    return out_
def route(raw):
    """AssetTable with the rows of every rider version; a table that has them all is returned as it is"""
    raw=without(raw,OLD_COPIES-{*RIDERS,*NEAR,*WHOLE});T=rules(raw);want=rows(T);bodies=[m for c,m in T]
    # rows that are there: only their conditions change
    for b,c in want:
        if b not in bodies:continue
        at=bodies.index(b);assert bodies.count(b)==1
        if T[at][0]==c:continue
        src=IsFile(raw);fs=sheet(src,0)[1]['fields'];f=IsFile(raw);obj=SK.__new__(SK);obj.K=f;obj.F=fs;obj.rows={0:offsets(src,0)[at]};obj.log=[];obj.nested(0,0,c)
        out=f.encode();test=IsFile(out);was,now=values(src,0),values(test,0)
        assert [r for r,(a,b_) in enumerate(zip(was,now,strict=True)) if a!=b_]==[at] and was[at][1][1:]==now[at][1][1:]
        assert cell(test,offsets(test,0)[at],fs[0])==c
        for j in range(1,5):assert values(test,j)==values(src,j)
        raw=out
    # the others go together behind the last copy, in their order, and behind the rows of the outfits themselves (Maria's and Castor's in Part 3 stand at the end of the table)
    new=[(b,c) for b,c in want if b not in bodies]
    if not new:return raw
    src=IsFile(raw);i,t=sheet(src,0);os_=offsets(src,0);fs=t['fields']
    copies=[r for r,b in enumerate(bodies) if b and COPY.fullmatch(b) and any('デフォルト衣装' in a or 'FWALT' in a for a in T[r][0])]
    # the template row only sets the body
    tm=next(r for r in copies if all(cell(src,os_[r],f) in (0,None,[],'',0.0) for f in fs[2:]) and not key(src,os_[r]))
    own={RIDERS[b][0] for b,_ in ((plain(b),c) for b,c in new) if b in RIDERS};at=max(copies[-1],*(r for r,b in enumerate(bodies) if plain(b) in own))+1
    f=IsFile(raw);put=Merger(f,src).insert_rows(i['name'],None,[os_[tm]]*len(new),t['rs'],at_index=at)
    obj=SK.__new__(SK);obj.K=f;obj.F=fs;obj.rows=dict(enumerate(put));obj.log=[]
    for k,(b,c) in enumerate(new):obj.nested(k,0,c);obj.sptr(k,1,b)
    out=f.encode();test=IsFile(out);was,now=values(src,0),values(test,0)
    assert now[:at]+now[at+len(new):]==was
    for o,(b,c) in zip(offsets(test,0)[at:],new):assert cell(test,o,fs[0])==c and cell(test,o,fs[1])==b
    for j in range(1,5):assert values(test,j)==values(src,j)
    return out
