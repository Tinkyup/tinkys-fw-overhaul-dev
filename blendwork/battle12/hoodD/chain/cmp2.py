import numpy as np,json
H='Credna • Hood revised|'; X='Credna • Original • CD_006_Dress|'
L={b:np.load('/home/claude/deliver195/native12/credna-chain/%s.npz'%b) for b in ('p7','p9','cur')}
cur=L['cur'][X+'co']; p9=L['p9'][H+'co']; moved=np.linalg.norm(p9-cur,axis=1)>1e-5
pos={}
for i,c in enumerate(cur): pos.setdefault(tuple(np.round(c,6)),[]).append(i)
g=[v for v in pos.values() if len(v)>1]
sp=[(grp,np.abs(p9[grp]-p9[grp].mean(0)).max()) for grp in g if np.abs(p9[grp]-p9[grp].mean(0)).max()>1e-6]
print('split groups',len(sp),'max spread %.5f'%max(s for _,s in sp),'all in moved:',all(moved[grp].all() for grp,_ in sp), 'partly moved', sum(moved[grp].any() and not moved[grp].all() for grp,_ in sp))
w9=json.loads(str(L['p9'][H+'w'])); wc=json.loads(str(L['cur'][X+'w']))
dw=[i for i in range(len(wc)) if w9[i]!=wc[i]]
print('weight diffs',len(dw),'in moved',sum(moved[i] for i in dw))
for i in dw[:5]: print(i,wc[i],w9[i])
print('max groups per vertex p9',max(len(w) for w in w9))
