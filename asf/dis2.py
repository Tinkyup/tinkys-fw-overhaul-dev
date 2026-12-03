import sys;sys.path.insert(0,'/home/claude/asf')
import asf2,dis as D
OPN=[o[0] for o in asf2.OPS]
def dis(m,f,out=print):
    for k,i in enumerate(f['bc']):
        op=OPN[i[0]]; a=i[1:-1]; note=''
        if op in ('CALL','CALLSYS','CALLINTF','Thiscall1'): note=D.fname(m,m['ufuncs'][a[0]])
        if op in ('PGA','PshGPtr','SetG4','CpyGtoV4','CpyVtoG4','LdGRdR4','PshG4') and a and a[0]<len(m['ugprops'])*0+10**9:
            if op in ('PGA','PshGPtr') and a[0]%2==0 and (a[0]>>1)<len(m['ustrings']): note='"'+m['ustrings'][a[0]>>1].decode('utf-8','replace')+'"'
        out(f'  {k:4} {op:10} {a} {note}')
if __name__=='__main__':
    m=asf2.load(sys.argv[1])
    for n,f in enumerate(m['funcs']):
        if f is None: continue
        nm=f['name'].decode('utf-8','replace')
        if len(sys.argv)<3: print(f'F{n} {nm} n={len(f.get("bc",[]))}')
        elif sys.argv[2] in nm: print('==',nm); dis(m,f)
