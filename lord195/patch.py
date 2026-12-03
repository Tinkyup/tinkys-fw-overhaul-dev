import sys,struct;sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
L=['カイ','ディートリヒ','セオドラ','レダ','ベルトラン','タリムーン','オルヘル','アナトリア']
want={}
for l in L:
    want[f'2部クリア_{l}篇']=1; want[f'2部正式クリア_{l}篇']=1; want[f'正式加入_{l}']=1
    if l!='セオドラ': want[f'{l}外伝_クリア']=3
H={core.id_hash(n):n for n in want}
def entry(h,v): return struct.pack('<I',h)+(bytes([v]) if 0<=v<=254 else b'\xff'+struct.pack('<i',v))
for fn in sys.argv[1:]:
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    f=core.SaveFile(core.unpack(raw)); maps=core.flag_maps(f)
    have={fl.hash for fm in maps for fl in fm.flags}
    for fm in maps:                      # fix values in place (no size change)
        for fl in fm.flags:
            if fl.hash in H and fl.value!=want[H[fl.hash]]:
                f.payload[fl.offset:fl.offset+(4 if fl.wide else 1)]=core.flag_bytes(fl,want[H[fl.hash]])
    find=lambda n:next(fm.index for fm in maps if any(x.hash==core.id_hash(n) for x in fm.flags))
    add={find('2部クリア'):b'',find('カイ外伝_クリア'):b''}; cnt={k:0 for k in add}
    for n,v in want.items():
        h=core.id_hash(n)
        if h in have or n.startswith('正式'): continue
        k=find('カイ外伝_クリア') if '外伝' in n else find('2部クリア')
        add[k]+=entry(h,v); cnt[k]+=1
    # one rebuild per map, later map first so earlier offsets stay valid
    for k in sorted(add,reverse=True):
        if not add[k]: continue
        fm=core.flag_maps(f)[k]; p=f.payload
        b=bytearray([p[fm.start+4]])+struct.pack('<H',len(fm.flags)+cnt[k])
        for fl in fm.flags:
            s=fl.offset-(5 if fl.wide else 4); b+=p[s:s+(9 if fl.wide else 5)]
        f=core.SaveFile(core.replace_content(f,fm.start,bytes(b+add[k])))
    open(path,'wb').write(core.pack(raw,f.payload))
    g=core.SaveFile(core.unpack(open(path,'rb').read()))
    got={H[fl.hash]:fl.value for fm in core.flag_maps(g) for fl in fm.flags if fl.hash in H}
    bad=[n for n,v in want.items() if n in got and got[n]!=v]; miss=[n for n in want if n not in got and not n.startswith('正式')]
    print(fn,'units',len(g.units()),'flags ok' if not bad and not miss else ('BAD',bad,miss),flush=True)
