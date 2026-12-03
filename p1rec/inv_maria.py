import sys;sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell,key
KW=['マーナ','Mna','マリア','マルティラ','月白','Maria','Mahna','MariaLook']
def rows(p):
    F=IsFile(open(p,'rb').read()); S=Schema(F); out={}
    for i in S.inst:
        t=S.types[i['type']]
        for r in range(i['count']):
            o=i['rows']+t['rs']*r
            try: v=(str(key(F,o)),)+tuple(str(cell(F,o,f)) for f in t['fields'])
            except Exception as e: v=('ERR',str(e))
            out.setdefault(i.get('name'),[]).append(v)
    return out
for fn in sys.argv[1:]:
    try:
        V=rows(f'gd/x/GameData/{fn}.bin'); M=rows(f'out143/04007EF01F8AE000/Mods/romfs/GameData/{fn}.bin')
    except Exception as e: print(fn,'ERR',e); continue
    for sh in M:
        vs=set(V.get(sh,[]))
        for v in M[sh]:
            s=' '.join(v)
            if v not in vs and any(k in s for k in KW):
                print(fn,sh,'|',s[:350])
