import re,sys,collections
f=sys.argv[1]; rows=[];V=collections.Counter();D={}
for l in open(f):
    m=re.search(r'PLATE (\S+)\s+anchored (\d+) Body max (\d+) deep ([\d.]+) frames (\d+) worst \S+ Dress max (\d+) deep ([\d.]+) frames (\d+) worst \S+ .* frames (\d+) WORST (.*)',l)
    if not m: continue
    rows.append((m[1],int(m[3]),float(m[4]),int(m[5]),int(m[6]),float(m[7]),int(m[8]),int(m[9])))
    for w in [x for x in m[10].split(';') if x.count(':')>=4]:
        o,i,d,fr,_=w.split(':',4); k=(o,int(i)); V[k]+=1; D[k]=max(D.get(k,0),float(d))
tf=sum(r[7] for r in rows)
print(f, 'clips',len(rows),'frames',tf)
print('Body: frames with any %d, deepest %.1f mm; Dress: frames with any %d, most verts %d, deepest %.1f mm'%(sum(r[3] for r in rows),max(r[2] for r in rows),sum(r[6] for r in rows),max(r[4] for r in rows),max(r[5] for r in rows)))
print('clips by Dress depth:',' '.join('%s:%.1f'%(r[0],r[5]) for r in sorted(rows,key=lambda r:-r[5])[:8]))
print('clips by Body depth:',' '.join('%s:%.1f'%(r[0],r[2]) for r in sorted(rows,key=lambda r:-r[2])[:8]))
print('vertices:',' '.join('%s:%d:%.1f(x%d)'%(k[0],k[1],D[k],V[k]) for k in sorted(V,key=lambda k:-D[k])[:20]))
