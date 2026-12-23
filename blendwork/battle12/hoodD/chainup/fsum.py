import json,collections
import sys
for n in sys.argv[1:]:
    R=[json.loads(l[5:]) for l in open('full/%s.log'%n) if l.startswith('MEAS ')]; mo=[r for r in R if r['clip']!='REST']
    print('==',n,'clips',len(mo),'frames',sum(r['frames'] for r in mo))
    for grp,rs in (('REST',[r for r in R if r['clip']=='REST']),('idle',[r for r in mo if 'Idle' in r['clip']]),('other',[r for r in mo if 'Idle' not in r['clip']])):
        out=[]
        for k in ('white','hood','banner','belt','pauldron','body'):
            fr=sum(r[k]['frames'] for r in rs); dep=max(r[k]['depth_mm'] for r in rs); pc=collections.Counter(); cl=sum(1 for r in rs if r[k]['frames'])
            for r in rs: pc.update({int(a):b for a,b in r[k]['pieces'].items()})
            out.append('%s %d fr/%d clips %.1fmm %s'%(k,fr,cl,dep,dict(pc.most_common(4)) if fr else ''))
        print(' ',grp,'(%d frames)'%sum(r['frames'] for r in rs),'\n    '+'\n    '.join(out))
        print('    heart under hood',sum(r['heart_under_hood'] for r in rs),'link max %.2f mm'%max(r['link_mm'] for r in rs))
    bad=[r['clip'] for r in mo if 'Idle' in r['clip'] and (r['hood']['frames'] or r['white']['frames'])]; print('  idle clips with hood/white crossings:',bad)
