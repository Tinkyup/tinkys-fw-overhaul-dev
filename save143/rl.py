import sys,struct,os; sys.path.insert(0,'/home/claude/save134')
from insp import *
def route_lists(p):
    f=core.SaveFile(p); T=core.SaveTree.read(p); N=T.nodes
    ud=f.block('GameUserData')
    for i,n in enumerate(N):
        if not (ud.start<=n.start<n.end<=ud.end): continue
        ks=[j for j in range(len(N)) if N[j].parent==i]
        if len(ks)==9 and sum(1 for j in ks if N[j].end-N[j].start==160)>=6:
            return f,T,i,ks,[[core.SaveUnit.read(f,s) for s in T._u_starts if N[j].start<=s<N[j].end] for j in ks]
def pool_units(f,T):
    b=f.block('UnitPool'); return [core.SaveUnit.read(f,s) for s in T._u_starts if b.start<=s<b.end]
