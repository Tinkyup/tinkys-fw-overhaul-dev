"""Native-first MSBT, SARC and icon merges. Run only in isolated staging."""
from common import *
import msbtx
from preview12_layout import unpack,archive
sys.path.insert(0,str(root/'iconjob'))
import bntx3
sys.path.insert(0,str(root/'iconjob/rd'))
from install import lookup_ok

decisions=[]
def texture_merge(rel,a,b,m):
    orig,native_ts,mod=map(bntx3.textures,(a,b,m))
    original={t.name:t.data for t in orig}
    order=bntx3.str_order(b)
    assert bntx3.build(native_ts,b,order)==b
    by={t.name:t for t in native_ts}
    for t in mod:
        if original.get(t.name)==t.data:continue
        if t.name not in by:
            native_ts.append(t)
            order.append(t.name)
            by[t.name]=t
        else:
            dst=by[t.name]
            assert dst.data in (original.get(t.name),t.data) and dst.size==t.size,t.name
            dst.data=t.data
        decisions.append((rel,t.name.decode(),'overhaul texture'))
    result=bntx3.build(native_ts,b,order)
    assert lookup_ok(result)
    assert [(t.name,t.data) for t in bntx3.textures(result)]==[(t.name,t.data) for t in native_ts]
    print('Verified',len(native_ts),'native + mod textures')
    return result

def messages(rel,a,b,m):
    old,new,mod=map(msbtx.Msbt,(a,b,m))
    if new.atr:
        new._ob=8+len(new.atr_recs)*new.atr_es
    def texts(obj):
        return {k:obj.texts[idx] for k,idx in obj.labels.items()}
    x,y,z=map(texts,(old,new,mod))
    expected=y.copy()
    for k in sorted(x.keys()|y.keys()|z.keys()):
        if x.get(k)==y.get(k)==z.get(k):continue
        reason='native'
        if k.startswith(('MID_FWLook','MID_FWH','MID_FWN')) and k not in y:
            reason='retired preview alias'
        elif k in z and z[k]!=x.get(k) and z[k]!=y.get(k):
            if y.get(k)!=x.get(k) and not k.startswith(('MSID_','MIID_')) and y.get(k,b'').strip(b'\0'):
                reason='native dialogue or roster'
            elif k in y:
                new.texts[new.labels[k]]=expected[k]=z[k]
                reason='overhaul edit'
            elif k not in x:
                # Use the same attribute prototype as the original custom label.
                j=mod.labels[k]
                like=next((l for l in new.labels if l in mod.labels and
                    (not mod.atr or mod.atr_recs[mod.labels[l]]==mod.atr_recs[j]) and
                    (mod.tsy is None or mod.tsy[mod.labels[l]]==mod.tsy[j])),None)
                if like is None:like=next(iter(new.labels))
                new.add(k,z[k],like)
                expected[k]=z[k]
                reason='overhaul addition'
        decisions.append((rel,k,reason))
    if expected==y:return b
    out=new.encode()
    assert texts(msbtx.Msbt(out))==expected
    return out

def layouts(rel,a,b,m):
    x,y,z=map(unpack,(a,b,m))
    result=y.copy()
    for k in sorted(x.keys()|y.keys()|z.keys()):
        if x.get(k)==y.get(k)==z.get(k):continue
        reason='native'
        if k.startswith('blyt/FW') or k in ('blyt/Common_SubMenu.bflyt','blyt/Hub_Temple_JobSelect.bflyt'):
            reason='native selector'
        elif k in z and z[k]!=x.get(k) and z[k]!=y.get(k):
            if k=='timg/__Combined.bntx':
                result[k]=texture_merge(rel,x[k],y[k],z[k])
                reason='texture merge'
            else:
                assert x.get(k)==y.get(k),k
                result[k]=z[k]
                reason='overhaul layout'
        decisions.append((rel,k,reason))
    if result==y:return b
    data=archive(b,result)
    assert unpack(data)==result
    return data
