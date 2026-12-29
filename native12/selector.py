"""Discard only the 131072 appearance backport. Preserve blessing and glow."""
from sites import *
import json

def split(x):
    path=root/'deliver195/preview12'
    labels=json.loads((path/'labels.json').read_text())
    preview={k-256 for k in json.loads((path/'written.json').read_text())}
    raw={p:d for n,p,d in records() if n.startswith('Mods/')}
    data=next((root/'out143'/title/'Mods/exefs').glob('DB*.ips')).read_bytes()
    before={}
    k=5
    while data[k:k+4]!=b'EEOF':
        addr,n=struct.unpack_from('>IH',data,k)
        assert n
        before[addr-256]=data[k+6:k+6+n]
        k+=6+n
    # The 131072 Protect fix of 2026-12-29 came after the source ZIP. protect_full.py carries it, so its words are left out here:
    # protect_source.json lists every address where the two IPS files differ through it.
    protect=set(json.loads((root/'native12/protect_source.json').read_text()))
    assert not protect&preview
    if any(before.get(p)!=raw.get(p) for p in protect):
        for p in protect:
            before.pop(p,None)
            if p in raw:before[p]=raw[p]
    assert data[k:]==b'EEOF' and before.keys()|preview==raw.keys()
    # The source ZIP may hold the older 80% of the army match; adapt.py writes 90% whichever it is.
    older={0xf3f774:(0x52800a09,0x52800b49)}
    word=lambda b:int.from_bytes(b,'little')
    assert all(raw[p]==w or p in older and {word(raw[p]),word(w)}<=set(older[p]) for p,w in before.items() if p not in preview)
    restore={p:before[p] for p in preview&before.keys()}
    assert len(restore)==2
    # preview12.py emits the selector first, then blessing and Agarthan glow.
    # Its sorted allocator uses chained gaps. Verify every external entry.
    assert labels['init']<labels['invcaller']<labels['blessEnable']<labels['agar']<labels['agout']
    keep=set()
    for p in preview-restore.keys():
        if labels['init']<=p<=labels['agout']+4:
            if p>=labels['blessEnable']:keep.add(p)
            continue
        if p==0x149d874:
            assert raw[p].hex()=='c0035fd6'
            continue
        w=int.from_bytes(raw[p],'little')
        assert w&0x7c000000==0x14000000,hex(p)
        dst=p+4*(((w&0x3ffffff)^0x2000000)-0x2000000)
        assert dst in labels.values()
        if dst>=labels['blessEnable']:keep.add(p)
    assert {p for p in keep if x[p//4]}=={0x727660,0x763c08,0x917bd0,0x918a9c,0x918adc,
           0x10a73e4,0x1491538,0x188fc7c,0x188fd3c,0x1890ef4,0x1a336c8,0x1a33b80}
    print(len(preview-keep-restore.keys()),'native selector replacements,',len(keep),'blessing and glow words')
    return preview-keep-restore.keys(),restore
