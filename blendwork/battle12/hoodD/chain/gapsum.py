import re
def rd(p):
    d={}
    for l in open(p):
        m=re.match(r'GAP (\S+)\s+pairs \d+\s+max link-gap change ([\d.]+) m\s+max in-set distance change ([\d.]+) m\s+hidden verts mean ([\d.]+) max (\d+) frames-with-any (\d+)/(\d+)',l)
        if m: d[m[1]]=tuple(float(x) for x in m.groups()[1:])
    return d
a=rd('gap8/summary3.log'); b=rd('gap9/summary3.log')
print('clips',len(a),len(b))
for nm,d in (('rigid p8',a),('bent p9',b)):
    print(nm,'max link change in motion %.6f, hidden-verts mean %.2f, worst frame %d, frames with any %d/%d'%(max(v[0] for v in d.values()),sum(v[2] for v in d.values())/len(d),max(v[3] for v in d.values()),sum(v[4] for v in d.values()),sum(v[5] for v in d.values())))
for c in sorted(b,key=lambda c:-b[c][3])[:5]: print(c,'p8',a[c][2:],'p9',b[c][2:])
