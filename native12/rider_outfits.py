"""Rider versions of outfits, native 1.2 (owner, 2026-12-24: "Most units with skirts and trains or puffy pants need special rider outfit
adjusted so they don't clip into mount"). Each one is approved by the owner from a picture before it goes in here.

A rider version is a copy of the outfit (blendwork/rider_outfits: recipe CD_xxxy.py, pack.py -> models/) with its own AssetTable row
[AID, 'デフォルト衣装', JID of a horse class, mounted or dismounted, 'FWT3', FOOT] -> 体モデル, like CD_045q. FWT3 = the Part 3 look, !FWALT = not the alternate look. A unit that dismounts in battle
keeps the rider version, as the class outfits keep theirs. In the hub and dungeons (where it keeps its class key), in scenes and in other classes the unit keeps the normal outfit. The row goes behind the last row of an outfit copy, because a later matching row wins."""
from tables12 import *
import re

HORSE=['JID_'+j for j in '軽騎兵 フォレストナイト バーディンガー カタフラクト トルバドール ハイエピタフ ボウナイト オリハルディア グレートナイト セーレ ヴァルキュリウム ザ・キャバリアー'.split()]
# copy: (outfit, unit, extra tokens, classes)
RIDERS={'CD_042q':('CD_042y','AID_ボナパルテ',['FWT3'],HORSE),
        'CD_z05':('CD_005','AID_スミルノス',['!FWALT'],HORSE),   # z = copy of an outfit without a letter, like CD_z18
        'CD_z31':('CD_031','AID_ダンテ',['!FWT3'],HORSE),
        'CD_z00':('CD_100','AID_クレオブロス',[],HORSE)}
# copy: the parts its outfit hides in map battles; the game's own row there is [AID, 'デフォルト衣装', BMAP / 施設戦闘] -> CD_100(-A)
MAP={'CD_z00':'(-A)'}
# no rider version in the hub and dungeons, where the game shows no mount (its own rows [拠点] and [ダンジョン] set 馬モデル null; the class key stays), nor in scenes
FOOT=['!拠点','!ダンジョン','!デモ','!劇場']
TABLE='romfs/GameData/AssetTable.bin'
MODELS=root/'blendwork/rider_outfits/models'
def conds(new):
    src,aid,extra,jids=RIDERS[new]
    return [[aid,'デフォルト衣装',j+d,*extra,*FOOT] for j in jids for d in ('','下馬')]
def rows():
    """[(body, conditions)] in the order they stand in the table"""
    return [e for new in RIDERS for e in [(new,conds(new))]+([(new+MAP[new],[c+[x] for c in conds(new) for x in ('BMAP','施設戦闘')])] if new in MAP else [])]
def files():
    """{path below Mods: bytes}"""
    return {f'romfs/Character/CD/{n[3:]}/{n}.{e}.zst':(MODELS/f'{n}.{e}.zst').read_bytes() for n in RIDERS for e in ('bfres','matb')}
def route(raw):
    """AssetTable with one row per rider version; a table that has them all is returned as it is"""
    for new,want in rows():
        src=IsFile(raw);i,t=sheet(src,0);os_=offsets(src,0);fs=t['fields']
        assert fs[1][:2]==('体モデル','string')
        bodies=[cell(src,o,fs[1]) for o in os_]
        if new in bodies:
            at=bodies.index(new);assert bodies.count(new)==1
            if cell(src,os_[at],fs[0])==want:continue
            # an earlier version of this row: only its conditions change
            f=IsFile(raw);obj=SK.__new__(SK);obj.K=f;obj.F=fs;obj.rows={0:os_[at]};obj.log=[];obj.nested(0,0,want)
            raw=f.encode();test=IsFile(raw);was,now=values(src,0),values(test,0)
            assert [r for r,(a,b) in enumerate(zip(was,now,strict=True)) if a!=b]==[at] and was[at][1][1:]==now[at][1][1:]
            assert cell(test,offsets(test,0)[at],fs[0])==want
            for j in range(1,5):assert values(test,j)==values(src,j)
            continue
        copies=[r for r,b in enumerate(bodies) if b and re.fullmatch(r'CD_(\d{3}[qr]|z\d\d)',b)]
        # the template row only sets the body
        tm=next(r for r in copies if all(cell(src,os_[r],f) in (0,None,[],'',0.0) for f in fs[2:]) and not key(src,os_[r]))
        f=IsFile(raw);at=copies[-1]+1 if new in RIDERS else bodies.index(new.split('(')[0])+1   # a map row stands right behind its outfit's row
        put=Merger(f,src).insert_rows(i['name'],None,[os_[tm]],t['rs'],at_index=at)
        obj=SK.__new__(SK);obj.K=f;obj.F=fs;obj.rows=dict(enumerate(put));obj.log=[]
        obj.nested(0,0,want);obj.sptr(0,1,new)
        out=f.encode();test=IsFile(out);was,now=values(src,0),values(test,0)
        assert now[:at]+now[at+1:]==was
        o=offsets(test,0)[at];assert cell(test,o,fs[0])==want and cell(test,o,fs[1])==new
        for j in range(1,5):assert values(test,j)==values(src,j)
        raw=out
    return raw
