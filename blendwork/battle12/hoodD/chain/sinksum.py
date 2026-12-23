import re,collections
D=collections.defaultdict(dict)
for l in open('sinkall.log'):
    m=re.match(r'SINK (\S+) (\S+)\s+link ([\d.]+) (.*)',l)
    if not m: continue
    vals=re.findall(r'(\S+) mean ([\d.]+) max (\d+) frames (\d+)/(\d+)',m[4])
    D[m[1]][m[2]]=(float(m[3]),{k:(float(a),int(b),int(c),int(d)) for k,a,b,c,d in vals})
for f,d in D.items():
    print(f,'clips',len(d),'max link-gap change in motion %.6f m'%max(v[0] for v in d.values()))
    for k in next(iter(d.values()))[1]:
        print('   %-18s mean per frame %.2f, worst frame %d, frames with any %d/%d'%(k,sum(v[1][k][0] for v in d.values())/len(d),max(v[1][k][1] for v in d.values()),sum(v[1][k][2] for v in d.values()),sum(v[1][k][3] for v in d.values())))
a,b=D['p9.blend'],D['p12.blend']
w=sorted(b,key=lambda c:-(b[c][1]['pauldron'][1]))[:5]
for c in w: print(c,'p9',a[c][1]['pauldron'],a[c][1]['shellhood'],'p12',b[c][1]['pauldron'],b[c][1]['shellhood'])
