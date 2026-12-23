import sys
p=sys.argv[1]; t=open(p,newline='').read(); nl='\r\n' if '\r\n' in t else '\n'; t=t.replace('\r\n','\n')
a="""            mix = follow*smooth((knee-y)/fade)*rear*keep
            ids = np.flatnonzero(mix>0)
            left = smooth((x[ids]+.14)/.28)
"""
b="""            mix = follow*smooth((knee-y)/fade)*rear*keep
            if k=='x06':
                # Credna's rear centre panel (|x| < .08) stays off the shins
                # and the crossing starts at its edges. Split between both
                # legs it sheared the panel pattern in wide stances (owner
                # 2026-12-23: "stretched and messy").
                mix = mix*smooth((np.abs(x)-.08)/.06)
            ids = np.flatnonzero(mix>0)
            if k=='x06':
                xx = np.sign(x[ids])*np.clip(np.abs(x[ids])-.08,0,None)*(.14/.06)
                left = smooth((xx+.14)/.28)
            else:
                left = smooth((x[ids]+.14)/.28)
"""
assert t.count(a)==1 or t.count(b)==1
if t.count(a)==1: t=t.replace(a,b); open(p,'w',newline='').write(t.replace('\n',nl)); print('edited',p)
else: print('already',p)
