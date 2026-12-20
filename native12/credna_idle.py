"""Layer the Blacksmith male axe idle only on Credna as the Eternal."""
from battle import IsFile,Merger,SK,edit,offsets,sheet,values,read
from common import sha
from pathlib import Path

ASSET='romfs/GameData/AssetTable.bin'
ANIM='romfs/GameData/AnimSet.bin'
IDLE=('IdleStart','IdleLoop','IdleDStart','IdleDLoop')
KEY='AB_989MA_W3'
DONOR='AB_342MA_W3'
SELECT=['AID_クレール','JID_ジ・エターナル','斧','!デモ','!劇場','!拠点','!ダンジョン']


def anim(raw):
    src=IsFile(raw)
    base=values(src,0)
    fields=sheet(src,0)[1]['fields']
    assert tuple(f[0] for f in fields[1:5])==IDLE
    rows=dict(base)
    assert rows[DONOR][1:5]==rows['AB_414MA_W3'][1:5]==('&',)*4
    target=(DONOR+'&',)*4
    template='AB_992FC_W2'
    if KEY in rows:
        assert rows[KEY][1:5]==target and rows[KEY][5:]==rows[template][5:]
        return raw
    sk=SK.__new__(SK)
    sk.K=IsFile(raw)
    sk.reload()
    sk.log=[]
    sk.clone(template,KEY)
    sk.sptr(KEY,0,'ジ・エターナル男斧_クレール')
    for i in range(1,5):
        sk.sptr(KEY,i,DONOR+'&')
    result=sk.K.encode()
    out=values(IsFile(result),0)
    assert out[:-1]==base and out[-1][0]==KEY
    assert out[-1][1][1:5]==target and out[-1][1][5:]==rows[template][5:]
    return result


def assets(raw):
    src=IsFile(raw)
    old=values(src,0)
    if any(r[11]==str([KEY]) for _,r in old):
        assert [r[0] for _,r in old if r[11]==str([KEY])]==[str([SELECT])]
        return raw
    i,t=sheet(src,0)
    assert t['fields'][11][0]=='アニメ'
    [pos]=[j for j,(_,r) in enumerate(old) if r[1]=='CD_x06']
    [n]=[j for j,(_,r) in enumerate(old) if r[11]=="['AB_992FC_W2']"]
    assert n!=pos
    dst=IsFile(raw)
    obj=Merger(dst,src).insert_rows(i['name'],None,[offsets(src,0)[n]],t['rs'],at_index=pos+1)
    bind=edit(dst,0,obj)
    bind.nested(0,0,[SELECT])
    bind.strs(0,11,[KEY])
    result=dst.encode()
    test=IsFile(result)
    rows=values(test,0)
    _,r=rows.pop(pos+1)
    assert rows==old and r[0]==str([SELECT]) and r[11]==str([KEY])
    assert all(v in ('None','0','[]','','0.0','-1') for j,v in enumerate(r) if j not in (0,11)),r
    assert values(test,1)==values(src,1)
    return result


def verify(out):
    raw,sets=((out/n).read_bytes() for n in (ASSET,ANIM))
    assert assets(raw)==raw and anim(sets)==sets
    body=values(IsFile(raw),0)
    assert any("JID_ジ・エターナル" in r[0] and "AB_414MA_W#" in r[11] for _,r in body)
    rows=dict(values(IsFile(sets),0))
    assert rows['AB_414MA_W3'][1:5]==('&',)*4
    for clip in IDLE:
        fname=f'{DONOR}_{clip}'
        data=read(out,f'romfs/Animation/AB/342MA/W3/{fname}.bfres.zst')
        assert data[:4]==b'FRES' and b'FSKA' in data and fname.encode() in data
    print('Credna Eternal axe',KEY,rows[KEY][:5],sha(raw),sha(sets))


def expand(dest,ledger):
    out=dest/'Mods'
    for rel,fn in ((ASSET,assets),(ANIM,anim)):
        p=out/rel
        data=p.read_bytes()
        patched=fn(data)
        [i]=[i for i,r in enumerate(ledger) if tuple(r[:2])==('Mods',rel)]
        r=ledger[i]
        assert sha(data)==r[-1]
        if patched!=data:
            backup=dest/('before-credna-'+p.name)
            if not backup.exists():backup.write_bytes(data)
            assert backup.read_bytes()==data
            p.write_bytes(patched)
            ledger[i]=(*r[:-1],sha(patched))
    verify(out)
