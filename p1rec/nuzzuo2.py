import sys,struct;sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
NUZ=core.id_hash('PID_ヌッツォ'); DA=core.id_hash('IID_闇剣エンジュラ'); POT=core.id_hash('IID_調合薬')
def recs(p):
    f=core.SaveFile(p); hb=struct.pack('<I',NUZ); i=0; out=[]
    while True:
        i=p.find(hb,i)
        if i<0: return out
        try:
            u=core.SaveUnit.read(f,i-10)
            if u.person==NUZ and 500<u.end-u.start<5000: out.append(u.start)
        except Exception: pass
        i+=1
for fn in sys.argv[1:]:
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    try: p=bytearray(core.unpack(raw))
    except Exception as e: print(fn,'skip'); continue
    log=[]
    for st in sorted(recs(p),reverse=True):
        f=core.SaveFile(p); u=core.SaveUnit.read(f,st); items=core.unit_items(f,u)
        nrm=[x for x in items if not x.magic]; mg=[x for x in items if x.magic]
        if not any(x.id==DA for x in nrm): continue
        nrm=[x for x in nrm if x.id!=DA]
        if len(nrm)==5 and not any(x.id==POT for x in nrm): nrm.append(core.Item(POT)); log.append('-DarkAngela +Medicine')
        else: log.append('-DarkAngela')
        p=bytearray(core.with_items(f,u,nrm+mg))
    if log:
        core.SaveTree.read(p); core.SaveFile(p).units(); open(path,'wb').write(core.pack(raw,p))
    print(fn,log)
