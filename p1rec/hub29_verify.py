import sys,struct,re,glob,os; sys.path.insert(0,'/home/claude'); import msbtx
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; B='/home/claude/p1rec/bak_hub29/'
codes=set(sys.argv[1].split(','))
show=sys.argv[2] if len(sys.argv)>2 else None
bad=0; n=0
for lang in ('USen','CNzh'):
    for f in sorted(glob.glob(G+lang+'/LG_[123]_M*.msbt.zst')):
        fn=os.path.basename(f); M,_=msbtx.load(f); O,_=msbtx.load(B+lang+'/'+fn); t=bytes(M.atr_tail); to=bytes(O.atr_tail)
        def g(X,tt,i,k):
            o=struct.unpack_from('<I',X.atr_recs[i],X.atr_pos[k])[0]-X._ob; return tt[o:tt.find(b'\0',o)]
        mine=lambda l: re.search(r'_M\d\d_(%s)_m01'%'|'.join(codes),l)
        for l,i in O.labels.items():
            if mine(l): continue
            if l not in M.labels: print('MISSING',lang,fn,l); bad+=1; continue
            j=M.labels[l]
            if O.texts[i]!=M.texts[j] or [g(O,to,i,k) for k in range(17)]!=[g(M,t,j,k) for k in range(17)] or [O.atr_recs[i][x] for x in (44,53,54,69)]!=[M.atr_recs[j][x] for x in (44,53,54,69)]: print('CHANGED',lang,fn,l); bad+=1
            n+=1
        for l in sorted(M.labels):
            if mine(l) and re.search(r'_\d{3}$',l):
                i=M.labels[l]; r=M.atr_recs[i]
                spk=g(M,t,i,3).decode(); ex=g(M,t,i,6).decode(); ref=g(M,t,i,14).decode()
                if (not spk or not ex or (r[53]==0 and not ref)) and l not in O.labels: print('NOVOICE/PORTRAIT',lang,fn,l,spk,ex,r[53],ref)
        if show and show in fn:
            for l in sorted(M.labels):
                if mine(l):
                    i=M.labels[l]; print(lang,l,repr(M.texts[i].decode()[:80]),[(k,g(M,t,i,k).decode()[:44]) for k in range(17) if g(M,t,i,k)],M.atr_recs[i][53])
print('unchanged entries checked',n,'problems',bad)
