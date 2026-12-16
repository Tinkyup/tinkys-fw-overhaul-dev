"""Mod ability design set. Run after older art passes. Only display-icon links change."""
from crest_render import *
from sk import SK
import msbtx,csv,json,hashlib
from collections import defaultdict
from zipfile import ZipFile, ZIP_DEFLATED
HERE=Path(__file__).resolve().parent
BACK=ROOT/'p1rec/bak_crests'
OUT=ROOT/'deliver195/Ability art'
ARC='Layout/Textures/Icon_System.arc.zst'
BIN='GameData/Skill.bin'
VAN=ROOT/'gd/x/GameData/Skill.bin'
def entries(section):
    rows=[line.split(' ',1) for line in (HERE/f'crest_{section}.txt').read_text().splitlines() if line]
    assert len(dict(rows))==len(rows)
    return dict(rows)
def plan(s):
    old=SK(VAN)
    new={k for k in s.rows if k and k not in old.rows}
    specs={'IconRD_'+k:v for section in ('set','people') for k,v in entries(section).items()}
    families={}
    for group,pre in [('commands','C'),('tiers','T')]:
        for key,recipe in entries(group).items():
            nm='IconRD_'+pre+hashlib.sha256(key.encode()).hexdigest()[:6]
            assert nm not in specs
            specs[nm]=recipe
            if group=='commands':
                ids=[key]
                if key=='SID_[e]FW_誘引':ids+=['SID_[e]FW_誘引4']
            else:
                # Vanilla rows stay untouched. Mod-added tiers share one emblem.
                base={'障壁':'障壁（クレドナ）','狙撃大回避':'狙撃大回避（カーラ）','特別な踊り':'特別な踊り（個人）'}.get(key,key)
                ids=[k for k in sorted(new) if k=='SID_FW_P_'+key or k.rstrip('＋')=='SID_'+base]
                if key=='瞬転':ids+=['SID_FW_瞬転_習得']
            assert ids and all(k in new for k in ids),key
            for k in ids:
                assert k not in families,k
                families[k]=nm
    labels=defaultdict(set)
    for k,n in families.items():labels[s.get(k,0)].add(n)
    for k in sorted(new):
        n=s.get(k,154)
        if n in specs or str(n).startswith('IconRD_Lin'):families[k]=n
        elif k not in families and n=='IconCombatArts_Special' and len(labels[s.get(k,0)])==1:
            families[k]=next(iter(labels[s.get(k,0)]))
    visible={k for k in new if s.get(k,0) and (s.get(k,8) or s.get(k,130)==237)}
    assert visible-set(families)=={'SID_FW_再生の天冠'},sorted(visible-set(families))
    assert set(specs)<=set(families.values()),set(specs)-set(families.values())
    print(len(visible),'named typed or display rows;',len(families),'links including helpers;',len(specs),'designs')
    return specs,families

def pixels(specs):
    result={k:render(v) for k,v in specs.items()}
    for k,center,rgb in [('IconRD_B17',18,[224,54,70]),('IconRD_B18',22,[20,181,142])]:
        im=result[k]
        # Keep the ivory rim, alternating jewel facets and the recessed centre.
        xx,yy=GX-center,GY-21
        inside=(yy>=-11)&(yy<13)&(abs(xx)<np.minimum(12,(13-yy)*.72))&(abs(xx)<yy+17)
        tint=down(inside)[:,:,None]*np.clip((im[:,:,:3].mean(2)-120)/90,0,1)[:,:,None]
        im[:,:,:3]=np.rint(im[:,:,:3]*(1-tint)+tint*rgb)
    return result
def name_map(s,links):
    m,_=msbtx.load(str(MOD/'Msg/USen/Skill.msbt.zst'))
    def name(k):
        label=s.get(k,0)
        if label not in m.labels:return label
        return m.texts[m.labels[label]].split(b'\x0e')[0].split(b'\0')[0].decode().strip()
    rows=defaultdict(list)
    for k,n in links.items():rows[n].append((name(k),k))
    return rows
def preview_set(imgs,rows):
    OUT.mkdir(exist_ok=True,parents=True)
    sheet(list(imgs.values()),2,OUT/'All.png')
    sheet(list(imgs.values()),1,OUT/'Native.png')
    for kind,prefix in [('Commands','C'),('Upgrades','T'),('Personals','P'),('Bonds','B')]:
        group=[img for key,img in imgs.items() if key.startswith('IconRD_'+prefix)]
        sheet(group,3,OUT/(kind+'.png'),10)
    with (OUT/'Index.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Row','Column','Icon','Ability','Skill ID'])
        for i,n in enumerate(imgs):
            for name,k in rows[n]:w.writerow([i//16+1,i%16+1,n,name,k])
def archive(imgs):
    d,o,start,end,x,ts=read(BACK/'Icon_System.arc.zst')
    order=bntx3.str_order(x)
    assert bntx3.build(ts,x,order)==x
    by={t.name:t for t in ts}
    template=by[b'IconSkill_Enemy^q']
    for name,img in imgs.items():
        nm=(name+'^q').encode()
        if nm in by:t=by[nm]
        else:
            t=copy.copy(template);t.brti=bytearray(template.brti);t.name=nm
            ts.append(t);order.append(nm)
        bh=1<<struct.unpack_from('<I',t.brti,0x34)[0]
        data=encode_rgba(img,bh)
        t.data=data+bytes(t.size-len(data))
    packed=bntx3.build(ts,x,order)
    assert lookup_ok(packed)
    return zstandard.ZstdCompressor(level=19,write_checksum=True).compress(resarc(d,o,start,end,packed))
def check(s,links,imgs,skill,arc):
    now=SK(skill)
    assert list(s.rows)==list(now.rows)
    for k in s.rows:
        if not k:continue
        assert s.K.data[s.o(k)+16:s.o(k)+24]==now.K.data[now.o(k)+16:now.o(k)+24]
        for j in range(len(s.F)):
            expected=links[k] if j==154 and k in links else s.get(k,j)
            assert now.get(k,j)==expected,(k,j)
    *_,before=read(BACK/'Icon_System.arc.zst')
    *_,ts=read(arc)
    assert [t.name for t in ts[:len(before)]]==[t.name for t in before]
    by={t.name.decode().removesuffix('^q'):t for t in ts}
    assert len(by)==len(ts)
    for n,img in imgs.items():
        assert np.array_equal(np.array(bc7view.decode_any(by[n]),np.uint8),img),n
    assert len(set(img.tobytes() for img in imgs.values()))==len(imgs)
    count=0
    for old,t in zip(before,ts):
        if old.name.decode().removesuffix('^q') not in imgs:
            assert bytes(t.data)==bytes(old.data);count+=1
    print(len(ts),'textures',count,'unchanged',len(before)-count,'replaced',len(ts)-len(before),'new')
def main():
    BACK.mkdir(exist_ok=True)
    for rel in (BIN,ARC):
        dest=BACK/Path(rel).name
        if not dest.exists():shutil.copy2(MOD/rel,dest)
    s=SK(BACK/'Skill.bin')
    specs,links=plan(s)
    imgs=pixels(specs)
    rows=name_map(s,links)
    if sys.argv[1:] and sys.argv[1]!='--install':
        root=Path(sys.argv[1]);check(s,links,imgs,root/BIN,root/ARC);return
    preview_set(imgs,rows)
    if not sys.argv[1:]:return
    candidate=OUT/'Skill.bin'
    out=SK(BACK/'Skill.bin')
    for k,n in sorted(links.items()):
        if out.get(k,154)!=n:out.sptr(k,154,n)
    out.save(str(candidate))
    arc=OUT/'Icon_System.arc.zst';arc.write_bytes(archive(imgs))
    check(s,links,imgs,candidate,arc)
    for tmp,rel in [(arc,ARC),(candidate,BIN)]:
        assert (MOD/rel).read_bytes() in ((BACK/tmp.name).read_bytes(),tmp.read_bytes()),('changed input',rel)
    for tmp,rel in [(arc,ARC),(candidate,BIN)]:
        staged=(MOD/rel).with_suffix('.creststage')
        shutil.copyfile(tmp,staged);staged.replace(MOD/rel)
    (HERE/'crest_links.json').write_text(json.dumps({k:v for k,v in links.items() if s.get(k,154)!=v},ensure_ascii=False,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
