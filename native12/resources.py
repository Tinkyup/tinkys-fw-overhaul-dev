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

def style_map(old,new):
    """Text style numbers moved between the two game versions: old number -> new, read from the lines both have."""
    seen=collections.defaultdict(collections.Counter)
    if old.tsy is not None and new.tsy is not None:
        for k,j in old.labels.items():
            if k in new.labels and old.texts[j]==new.texts[new.labels[k]]:seen[old.tsy[j]][new.tsy[new.labels[k]]]+=1
    return {k:c.most_common(1)[0][0] for k,c in seen.items()}

def fields(msg,k):
    """Attributes of one line, {byte offset: string or byte}; string fields are the ones msbtx found (atr_pos)."""
    r=msg.atr_recs[msg.labels[k]]
    base=8+len(msg.atr_recs)*msg.atr_es if not hasattr(msg,'_ob') else msg._ob
    out={}
    p=0
    while p<msg.atr_es:
        if p in msg.atr_pos:
            q=struct.unpack_from('<I',r,p)[0]-base
            out[p]=msg.atr_tail[q:msg.atr_tail.index(b'\0',q)]
            p+=4
        else:
            out[p]=r[p]
            p+=1
    return out

def attributes(old,new,mod,out,styles):
    """Give the overhaul's lines in `out` their own speaker, portrait, motion, voice and style again.

    messages() only carried the text over: an added line got the attributes of another line (the first label of the file
    when no equal one was found), an overhaul line on a label the game left blank kept the blank's. A line whose text is
    the game's own 1.2 text is left alone. Per field: the overhaul's value when it differs from 131072, else 1.2's.
    Returns the changed labels."""
    if not out.atr:return []
    assert old.atr_pos==new.atr_pos==mod.atr_pos==out.atr_pos and old.atr_es==new.atr_es==mod.atr_es==out.atr_es
    text=lambda o,k:o.texts[o.labels[k]] if k in o.labels else None
    pool={}
    changed=[]
    for k in sorted(mod.labels):
        if k not in out.labels or text(out,k)!=text(mod,k):continue
        if k in new.labels and k in old.labels and fields(mod,k)==fields(old,k):continue
        if k in new.labels and k not in old.labels and text(new,k)==text(out,k):continue
        want=fields(mod,k)
        if k in new.labels and k in old.labels:
            v,n=fields(old,k),fields(new,k)
            want={p:n[p] if x==v[p] else x for p,x in want.items()}
        style=None
        if out.tsy is not None:
            style=mod.tsy[mod.labels[k]]
            if k in new.labels and k in old.labels and style==old.tsy[old.labels[k]]:style=new.tsy[new.labels[k]]
            else:style=styles.get(style,out.tsy[out.labels[k]])
            # Help text: the game never uses the skill name style (25) here, three overhaul labels did by mistake.
            if k.startswith('MSID_H_') and style==25:style=out.tsy[out.labels[k]]
        have=fields(out,k)
        if have==want and (style is None or out.tsy[out.labels[k]]==style):continue
        r=out.atr_recs[out.labels[k]]
        for p,x in want.items():
            if have[p]==x:continue
            if p in out.atr_pos:
                if x not in pool:
                    pool[x]=len(out.atr_tail)
                    out.atr_tail+=x+b'\0'
                struct.pack_into('<I',r,p,pool[x]+out._ob)
            else:r[p]=x
        if style is not None:out.tsy[out.labels[k]]=style
        assert fields(out,k)==want
        changed.append(k)
    return changed

def removed(old,new,mod):
    """Lines the overhaul took out of the game's file and 1.2 did not touch (rebuilt chats leave no blank page behind)."""
    text=lambda o,k:o.texts[o.labels[k]]
    return [k for k in sorted(old.labels) if k not in mod.labels and k in new.labels and text(old,k)==text(new,k)]

def drop(msg,k):
    j=msg.labels.pop(k)
    msg.bucket_order.remove(k)
    assert j not in msg.labels.values()
    del msg.texts[j]
    if msg.atr:del msg.atr_recs[j]
    if msg.tsy is not None:del msg.tsy[j]
    if msg.aocm is not None:del msg.aocm[j]
    for q,v in msg.labels.items():
        if v>j:msg.labels[q]=v-1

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
    moved=attributes(old,msbtx.Msbt(b),mod,new,style_map(old,msbtx.Msbt(b)))
    decisions.extend((rel,k,'overhaul speaker and style') for k in moved)
    for k in removed(old,msbtx.Msbt(b),mod):
        drop(new,k)
        expected.pop(k)
        decisions.append((rel,k,'overhaul removal'))
    if expected==y and not moved:return b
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
