import sys,struct;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
def rows(path,groups,labels):
    F=IsFile(open(path,'rb').read()); S=Schema(F)
    out=[]
    for iname in ('イベント範囲','ロケータ'):
        t=[S.types[i['type']] for i in S.inst if i['name']==iname][0]
        for lo,n in F.labels:
            if n not in groups: continue
            try: c=struct.unpack_from('<H',F.data,lo+0x12)[0]; tg=F.target(lo+0x20)
            except Exception: continue
            if not (tg and tg[0]=='d'): continue
            for k in range(c):
                o=tg[1]+t['rs']*k
                try: vals=[(f[0],f[1],f[3],cell(F,o,f)) for f in t['fields']]
                except Exception: continue
                if vals[0][3] in labels: out.append((n,o,vals))
    return F,S,out
if __name__=='__main__':
    F,S,R=rows(sys.argv[1],{'イベント_A1','イベント_A50','イベント_A60','ロケータ_A50_Vファストトラベル','ロケータ_A60_Vファストトラベル'},
        {'A60へ','A60-闘技場地下区画側へ','地下道の扉-アウロラ私室側施錠','地下道の扉-アウロラ私室側解放','地下道の扉-地下牢側施錠','地下道の扉-地下牢側解放','ファストトラベル_闘技場地下区画','ファストトラベル_下水道'})
    for n,o,v in R:
        print(n,hex(o),[(a,off,c) for a,ty,off,c in v if c not in (0,None,[],'',0.0) and ty in ('string','string[]')])
