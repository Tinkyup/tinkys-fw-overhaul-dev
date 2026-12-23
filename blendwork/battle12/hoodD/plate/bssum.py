import re,sys
for f in sys.argv[1:]:
    R=[]
    for l in open(f):
        m=re.search(r'BODY (\S+)\s+anchored (\d+) Body max (\d+) deep ([\d.]+) frames (\d+) worst \S+ frames (\d+)',l)
        if m: R.append((m[1],int(m[2]),int(m[3]),float(m[4]),int(m[5]),int(m[6])))
    print(f,'clips',len(R),'anchored',R[0][1],'frames with skin through the plate %d of %d, most verts %d, deepest %.1f mm;'%(sum(r[4] for r in R),sum(r[5] for r in R),max(r[2] for r in R),max(r[3] for r in R)),'worst',' '.join('%s:%.1f'%(r[0],r[3]) for r in sorted(R,key=lambda r:-r[3])[:5]))
