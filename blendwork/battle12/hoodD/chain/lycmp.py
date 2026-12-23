import re
def rd(p):
    d={}
    for l in open(p):
        m=re.match(r'LY (\S+)\s+\S+\s+banner_over mean ([\d.]+) max (\d+) \| charm_under mean ([\d.]+) max (\d+)',l)
        if m: d[m[1]]=(float(m[2]),int(m[3]),float(m[4]),int(m[5]))
    return d
a=rd('ly_7/summary.log'); b=rd('ly_8/summary.log')
print('clips',len(a),len(b))
for k in ('banner_over mean',0),('charm_under mean',2),('charm_under max',3):
    print(k[0],'p7 avg %.1f  p8 avg %.1f'%(sum(v[k[1]] for v in a.values())/len(a),sum(v[k[1]] for v in b.values())/len(b)))
w=sorted(b,key=lambda c:-b[c][3])[:6]
for c in w: print(c,'p7',a.get(c),'p8',b[c])
