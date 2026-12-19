"""Extend unique context matches across repeated instructions between verified anchors."""
from sites import *
import json

def pairs(a,b):
    r=10
    src=windows(a,r)
    dst=windows(b,r)
    # Only use a window unique in both builds.
    ix=src.argsort()
    iy=dst.argsort()
    def singles(x,i):
        v=x[i]
        return i[(v!=np.roll(v,1)) & (v!=np.roll(v,-1))]
    left,right=singles(src,ix),singles(dst,iy)
    left=left[left%16==0]
    idx=np.searchsorted(dst[right],src[left]).clip(max=len(right)-1)
    ok=src[left]==dst[right[idx]]
    order=np.argsort(left[ok])
    i,j=left[ok][order],right[idx[ok]][order]
    valid=np.ones(len(i),bool)
    for k in range(2*r+1):valid&=a[i+k]==b[j+k]
    return i[valid]+r,j[valid]+r

def main():
    x,y=map(text_segment,(old,native))
    a,b=map(anchors,map(normalize,(x,y)))
    i,j=pairs(a,b)
    np.savez(work/'anchors.npz',i=i,j=j)
    import functools
    @functools.lru_cache(None)
    def counts(t,op):
        left,right=i[t-1],i[t]
        low,high=j[t-1],j[t]
        if not 0<high-low<65536 or right-left>=65536:return [],[]
        return np.flatnonzero(a[left:right]==op)+left,np.flatnonzero(b[low:high]==op)+low
    def match(p):
        t=np.searchsorted(i,p)
        if not 0<t<len(i):return None
        left,right=i[t-1],i[t]
        d=j[t]-right
        if j[t-1]-left==d and right-left<=65536:
            if np.array_equal(a[left-10:right+11],b[left+d-10:right+d+11]):return int(p+d)
        # Walk from each bound independently. Reject disagreeing matches.
        hits=set()
        for origin,target in [(left,j[t-1]),(right,j[t])]:
            shift=target-origin
            lo,hi=sorted([origin,p])
            if hi-lo>65536 or lo+shift<10 or hi+shift+11>=len(b):continue
            if np.array_equal(a[lo-10:hi+11],b[lo+shift-10:hi+shift+11]):
                hits.add(int(p+shift))
        if len(hits)==1:return hits.pop()
        return None
    def rank(p):
        t=np.searchsorted(i,p,side='right')
        if not 0<t<len(i):return None
        prev,new=counts(t,a[p])
        if len(prev)!=len(new) or not len(prev):return None
        q=int(new[np.searchsorted(prev,p)])
        if sum(a[p-10:p+11]==b[q-10:q+11])>=14:return q
    def load(name):
        with (work/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
    for filename in ('skill-limit','records'):
        rows=load(filename+'.csv')
        seen={}
        for r in rows:
            p=int(r['Old'],16)//4
            candidate=r['Candidate']
            q=match(p) if p<len(x) and x[p] else None
            state='unresolved'
            r['Aligned']=''
            if p>=len(x):state='data'
            elif not x[p]:state='injection'
            elif q is not None:
                if candidate and int(candidate,16)//4!=q:state='conflict'
                elif x[p]!=y[q]:state='relocated operand'
                else:state='anchored'
            elif (q:=rank(p)) is not None:
                if candidate and int(candidate,16)//4!=q:state='conflict'
                elif x[p]!=y[q]:state='relocated operand'
                else:state='ordered'
            elif candidate:
                q=int(candidate,16)//4
                state='unique' if int(r['Radius'])>=10 and x[p]==y[q] else 'review'
            if q is not None:
                r['Aligned']=hex(q*4)
                if q in seen and seen[q]!=p:state='collision'
                seen[q]=p
            r['Evidence']=state
        report(filename+'-aligned.csv',' '.join(rows[0]),[r.values() for r in rows])
        print(filename,collections.Counter(r['Evidence'] for r in rows),flush=True)
if __name__=='__main__':main()
