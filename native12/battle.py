"""Register three battle looks, after native table composition."""
from divine import *

def edit(f,j,rows):
    obj=SK.__new__(SK)
    obj.K=f;obj.F=sheet(f,j)[1]['fields'];obj.rows=dict(enumerate(rows));obj.log=[]
    return obj

def body(k):
    # Mars's personal sheath and its shadow both use PartsA. Leave it visible.
    return 'CD_'+k

def route(raw):
    src,f=IsFile(raw),IsFile(raw)
    i,t=sheet(src,0)
    os_=offsets(src,0)
    def get(n,a):return cell(src,os_[n],t['fields'][a])
    [z]=[n for n in range(len(os_)) if get(n,1)=='CD_z07']
    assert get(z,0)==[['AID_カーラ','デフォルト衣装','JID_ジ・アプサラス']]
    edit(f,0,[os_[z]]).nested(0,0,[get(z,0)[0]+['!FWALT']])
    for k,_,pid,_,_ in reversed(sorted(looks)):
        aid='AID_'+pid
        [n]=[n for n in range(z) if get(n,1)=='CD_'+('0'+k[1:]) and [aid,'デフォルト衣装'] in get(n,0)]
        r=Merger(f,src).insert_rows(i['name'],None,[os_[n]],t['rs'],at_index=n+1)
        o=edit(f,0,r)
        o.nested(0,0,[[aid,'FWALT','!デモ','!劇場']])
        o.sptr(0,1,body(k))
        o.sptr(0,19,'Heels' if k=='x07' else 'Boots')
    i,t=sheet(src,1)
    ref=src.find_label('CD_002x')
    for k,_,_,_,bone in looks:
        m=Merger(f,src)
        m.src_lab[ref]='CD_'+k
        r=m.insert_rows(i['name'],None,[ref],t['rs'])
        f.set_ptr(r[0]+8,('s','CD_'+k))
        edit(f,1,r).sptr(0,4,'Model_Legend_RadialB (Jnt_C_Spine1)\nModel_Legend_RadialB ('+bone+')')
    result=f.encode()
    dest=IsFile(result)
    oldrows=values(src,0)
    newrows=values(dest,0)
    for k,_,pid,_,bone in looks:
        [n]=[n for n,(_,r) in enumerate(newrows) if r[1]==body(k)]
        assert newrows[n][1][0]==str([['AID_'+pid,'FWALT','!デモ','!劇場']])
        newrows.pop(n)
    assert '!FWALT' in newrows[z][1][0]
    assert newrows[:z]+newrows[z+1:]==oldrows[:z]+oldrows[z+1:]
    aura=values(dest,1)
    assert aura[:-3]==values(src,1)
    for (key_,v),(k,_,_,_,bone) in zip(aura[-3:],looks):
        assert key_=='CD_'+k and bone in v[4] and v[4].count('RadialB')==2
    return result

def expand(dest,ledger):
    table='romfs/GameData/AssetTable.bin'
    out=dest/'Mods'
    backup=dest/'before-battle.bin.bak'
    if not backup.exists():backup.write_bytes((out/table).read_bytes())
    raw=backup.read_bytes()
    data=route(raw)
    assert (out/table).read_bytes() in (raw,data)
    (out/table).write_bytes(data)
    [i]=[i for i,r in enumerate(ledger) if r[:2]==('Mods',table)]
    r=ledger[i]
    ledger[i]=(*r[:2],r[2]+' + divine battle outfits',*r[3:-1],sha(data))
    for look in looks:
        for p in model(out,look):
            rel=p.relative_to(work/'atelier/Mods').as_posix()
            assert not ancestor(rel).exists() and not (native/rel).exists()
            q=out/rel
            q.parent.mkdir(exist_ok=True,parents=True)
            q.write_bytes(p.read_bytes())
            entry=('Mods',rel,'divine battle outfit','-','-','-',sha(decode(q.read_bytes())))
            if entry not in ledger:ledger.append(entry)

def particles(composed,reserved,modules,result,extra):
    # The generic radial emitter normalizes linear RGB after converting unit
    # colours. At that one site substitute the signature's already-linear RGB.
    from growth_hooks import assemble
    out=work/(work/'latest.txt').read_text().strip()/'Mods'
    i=next(i for i,r in enumerate(result) if r[1]=='0x1233250')
    path,_,addr,*_=result[i]
    site=int(addr,16)
    mod=modules[path]
    assert path.startswith('Divine Glow') and mod[site]==0x1e296900 and mod[site+4]==0x1e2a6800
    gap=composed['gapasm']
    used=reserved.union(*(set(m) for m in modules.values()))
    gap.used=lambda:used
    seq=[('L','Start'),'ldrb w8,[x19,#0xb8]','and w9,w8,#1','cbnz w9,{Heap}',
         'lsr w10,w8,#1','add x11,x19,#0xb9','b {Name}',
         ('L','Heap'),'ldp x10,x11,[x19,#0xc0]',
         ('L','Name'),'cmp x10,#6','b.lo {Done}','cbz x11,{Done}',
         'ldr w8,[x11]','movz w9,#0x4443','movk w9,#0x785f,lsl #16',
         'cmp w8,w9','b.ne {Done}','ldrh w8,[x11,#4]']
    for k,_,_,weapon,_ in looks:
        h=int.from_bytes(k[1:3].encode(),'little')
        seq += [f'mov w9,#{h}','cmp w8,w9',f'b.ne {{N{k}}}']
        for j,v in enumerate(emission(out,weapon)):
            lo,hi=struct.unpack('<HH',struct.pack('<f',v))
            seq+=[f'movz w9,#{lo}',f'movk w9,#{hi},lsl #16',f'fmov s{8+j},w9']
        seq+=['b {Done}',('L','N'+k)]
    seq += [('L','Done'),'fmaxnm s0,s8,s9',f'b @{site+4:#x}']
    labels,words=assemble(seq,gap)
    mod[site]=gap.b(site,labels['Start'])
    result[i]=(*result[i][:-1],hex(mod[site]))
    for a,w in words.items():
        assert a not in used
        mod[a]=w
        extra.append((path,hex(a),hex(w),'battle outfit signature RGB'))
