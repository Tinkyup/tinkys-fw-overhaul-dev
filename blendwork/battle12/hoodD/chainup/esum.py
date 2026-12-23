import json,sys
for f in sys.argv[1:]:
    R=[json.loads(l[5:]) for l in open(f) if l.startswith('MEAS ')]
    def s(rs,k): return '%4d/%4.1f'%(sum(r[k]['frames'] for r in rs),max(r[k]['depth_mm'] for r in rs))
    I=[r for r in R if 'Idle' in r['clip'] or r['clip']=='REST']; A=[r for r in R if r not in I]
    print(f.ljust(12),'IDLE',sum(r['frames'] for r in I),' '.join(k[:5]+' '+s(I,k) for k in ('white','hood','banner','belt','pauldron')),'| ATK',sum(r['frames'] for r in A),' '.join(k[:5]+' '+s(A,k) for k in ('white','hood','banner','belt')))
