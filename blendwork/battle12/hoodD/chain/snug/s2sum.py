import re,collections
D=collections.defaultdict(lambda:collections.defaultdict(list)); P=collections.defaultdict(collections.Counter)
for l in open('g13/all16.log'):
    if not l.startswith('SINK2'): continue
    f=l.split()[1]
    for k,a,b,c,d in re.findall(r'(\S+) mean ([\d.]+) max (\d+) frames (\d+)/(\d+)',l): D[f][k].append((float(a),int(b),int(c),int(d)))
    for k,pc,v in re.findall(r'(\S+?):(\d+):(\d+)',l.split(' PER ')[1]): P[f][(k,int(pc))]+=int(v)
for f in D:
    print(f)
    for k,v in D[f].items(): print('   %-18s mean per frame %.2f worst frame %d frames with any %d/%d'%(k,sum(x[0] for x in v)/len(v),max(x[1] for x in v),sum(x[2] for x in v),sum(x[3] for x in v)))
    print('   top pieces',P[f].most_common(8))
