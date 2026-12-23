import numpy as np,json
H='Credna • Hood revised|'; X='Credna • Original • CD_006_Dress|'
L={b:np.load('/home/claude/deliver195/native12/credna-chain/%s.npz'%b) for b in ('p7','p8','p9','cur')}
cur=L['cur'][X+'co']
for b in ('p7','p8','p9'):
    h=L[b][H+'co']; print(b,'hood verts',len(h),'faces same as cur x06:',json.loads(str(L[b][H+'f']))==json.loads(str(L['cur'][X+'f'])))
    d=np.linalg.norm(h-cur,axis=1); print('  vs current Credna.blend x06: moved>1e-5',(d>1e-5).sum(),'max %.4f'%d.max())
    print('  weights same as cur:',json.loads(str(L[b][H+'w']))==json.loads(str(L['cur'][X+'w'])))
a=L['p7'][H+'co'];b=L['p9'][H+'co'];m=np.linalg.norm(a-b,axis=1)>1e-6; print('p7->p9 moved',m.sum())
# rejoin as apply_hood: group by cur position? apply_hood grouped by old x06 positions; check groups in cur by coincident positions
pos={}
for i,c in enumerate(cur): pos.setdefault(tuple(np.round(c,6)),[]).append(i)
g=[v for v in pos.values() if len(v)>1]; print('coincident groups in cur',len(g))
# for p7: does mean-of-group of p7 equal cur?
for nm in ('p7','p9'):
    C=L[nm][H+'co'].copy()
    for grp in g: C[grp]=C[grp].mean(0)
    d=np.linalg.norm(C-cur,axis=1); print(nm,'rejoined vs cur: moved',(d>1e-5).sum(),'max %.4f'%d.max())
    sp=sum(1 for grp in g if np.abs(L[nm][H+'co'][grp]-L[nm][H+'co'][grp].mean(0)).max()>1e-6); print('  split groups',sp)
