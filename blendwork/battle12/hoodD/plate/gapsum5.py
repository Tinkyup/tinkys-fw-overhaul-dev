import re,collections,sys
D=collections.defaultdict(list)
for l in open(sys.argv[1] if len(sys.argv)>1 else 'g13/all.log'):
    m=re.match(r'LINK (\S+) (\S+)\s+pairs (\d+) max-opening ([-\d.]+) frame (\S+) pieces (\(.*?\)) shellback min ([\d.]+) maxmin ([\d.]+) maxmed ([\d.]+) frames (\d+)',l)
    if m: D[m[1]].append((float(m[4]),m[2],m[5],m[6],float(m[7]),float(m[8]),float(m[9]),int(m[3])))
for f,v in sorted(D.items()):
    v.sort(reverse=True); print(f,len(v),'pairs',v[0][7],'worst %.2f mm'%(v[0][0]*1000),v[0][1:4],'2nd %.2f %s %s'%(v[1][0]*1000,v[1][1],v[1][3]),'clips>2mm',sum(x[0]>0.002 for x in v),'shellback min %.2f maxmin %.2f maxmed %.2f mm'%(min(x[4] for x in v)*1000,max(x[5] for x in v)*1000,max(x[6] for x in v)*1000))
