"""Expand the native Salvation appearance reward to playable people."""
from tables12 import *
from resources import msbtx
from outfit_alt_data import P3_PIDS

def expand(dest,ledger):
    gd=dest/'Mods/romfs/GameData'
    rel='romfs/GameData/Costume_P2.bin'
    src=native/rel
    a=SK(src)
    stock=list(a.rows)
    people=SK(gd/'Person.bin')
    roster=[k for k in people.rows if people.get(k,3)&1]
    assert len(stock)==5 and set(stock)<=set(P3_PIDS)<=set(roster)
    for pid in roster:
        if pid not in stock:a.clone('PID_ディートリヒ',pid)
    for pid in roster:
        assert a.get(pid,0)==['3部','因果報酬_レベル_容姿変更1']
        # Native exclusion keys are checked before inserting any subsequent
        # outfit key, including FWT3 in the resolver's default Part 3 path.
        a.strs(pid,1,a.get(pid,1)+['FWT3','FWALT'])
        a.strs(pid,2,a.get(pid,2)+['FWP12'])
    path=dest/'Outfit Unlock'/rel
    path.write_bytes(a.K.encode())
    test=SK(path)
    assert set(test.rows)==set(roster)
    for k in roster:
        assert all(test.get(k,j)==a.get(k,j) for j in range(3))
        assert '3部' in test.get(k,1) and 'FWP12' in test.get(k,2)
    ledger.append(('Outfit Unlock',rel,'Salvation look roster','-',sha(src.read_bytes()),'-',sha(path.read_bytes())))
    for i,r in enumerate(ledger):
        if r[0]!='Mods' or not r[1].endswith('/Achievement.msbt.zst'):continue
        lang=r[1].split('/')[2]
        if lang not in ('USen','EUen','CNzh'):continue
        p=dest/r[0]/r[1]
        raw=decode(p.read_bytes())
        m=msbtx.Msbt(raw)
        if m.atr:m._ob=8+len(m.atr_recs)*m.atr_es
        texts=list(m.texts)
        name,helptext=('切换容貌（全体伙伴）','在救世篇，可通过“更改外观”\n将所有拥有过去容貌的伙伴\n切换为过去的容貌。') if lang=='CNzh' else (
            'Change Look (All Allies)','In the Salvation arc, use Change Look to switch\nany ally with a previous design back to that look.')
        for prefix,text in [('MATID_',name),('MATID_H_',helptext)]:
            assert len(text.splitlines())<=3 and max(map(len,text.splitlines()))<=(24 if lang=='CNzh' else 55)
            m.texts[m.labels[prefix+'Reward_ChangeFigure1']]=text.encode()+b'\0'
        result=m.encode()
        assert msbtx.Msbt(result).texts==m.texts and sum(a!=b for a,b in zip(texts,m.texts))==2
        p.write_bytes(zstandard.ZstdCompressor(level=6).compress(result))
        ledger[i]=(*r[:2],'merged + Salvation look description',*r[3:-1],sha(result))
    war_label(dest,ledger)
    print(len(roster),'playable look records')

def war_label(dest,ledger):
    # The removed Default choice supplies Bertrand's third localized label.
    seen=set()
    for i,r in enumerate(ledger):
        if r[0]!='Mods' or not r[1].endswith('/System.msbt.zst'):continue
        lang=r[1].split('/')[2]
        if lang not in ('USen','EUen','CNzh'):continue
        p=dest/r[0]/r[1]
        m=msbtx.Msbt(decode(p.read_bytes()))
        if m.atr:m._ob=8+len(m.atr_recs)*m.atr_es
        m.texts[m.labels['MID_EquipPreview_Costume_Default']]=(
            '过去（战争篇）' if lang=='CNzh' else 'Past (War)').encode()+b'\0'
        result=m.encode()
        assert msbtx.Msbt(result).texts==m.texts
        p.write_bytes(zstandard.ZstdCompressor(level=6).compress(result))
        ledger[i]=(*r[:-1],sha(result))
        seen.add(lang)
    assert len(seen)==3
