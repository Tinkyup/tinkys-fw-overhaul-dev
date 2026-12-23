import json,sys,collections
for f in sys.argv[1:]:
    R=[json.loads(l[5:]) for l in open(f) if l.startswith('MEAS ')]
    if not R: print(f,'empty'); continue
    rest=[r for r in R if r['clip']=='REST']; mo=[r for r in R if r['clip']!='REST']
    def agg(key,rs):
        fr=sum(r[key]['frames'] for r in rs); dep=max(r[key]['depth_mm'] for r in rs); mc=min(r[key]['minclear_mm'] for r in rs); pc=collections.Counter()
        for r in rs: pc.update({int(k):v for k,v in r[key]['pieces'].items()})
        return '%s %d fr %.1fmm clr %.1f %s'%(key,fr,dep,mc,dict(pc.most_common(5)))
    print(f,'frames',sum(r['frames'] for r in mo),'| REST',' ; '.join(agg(k,rest) for k in ('white','hood','belt')))
    print('   MOTION',' ; '.join(agg(k,mo) for k in ('white','hood','banner','belt')),'| heart_under_hood fr',sum(r['heart_under_hood'] for r in mo),'| link max %.2f'%max(r['link_mm'] for r in mo))
