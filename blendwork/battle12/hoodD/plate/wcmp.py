"""For the 414a Dress vertices under the hood's back (as plate_sink.py BACK anchors them), compare their weights with
the hood's interpolated weights at the anchor point."""
import bpy,os,numpy as np,collections
os.environ.setdefault('CLIP','414MA_W3_IdleLoop')
src=open('/home/claude/deliver195/native12/credna-snug/plate_sink.py',encoding='utf-8').read().split("clip=os.environ['CLIP']")[0]
exec(src)
def wv(o,i): return {o.vertex_groups[g.group].name:g.weight for g in o.data.vertices[i].groups if g.weight>0}
for nm,i,ti,bc,s0,d0 in ANC:
    if nm!='Credna • CD_414a_Dress' or i not in (10812,11348,11340,10888,8623,2764): continue
    hw=collections.Counter()
    for b,vi in zip(bc,HT[ti]):
        for k,v in wv(N,vi).items(): hw[k]+=b*v
    print(i,'gap %.1f'%(d0*1000),'plate',{k:round(v,2) for k,v in wv(O[nm],i).items()},'hood',{k:round(v,2) for k,v in hw.items() if v>0.02})
