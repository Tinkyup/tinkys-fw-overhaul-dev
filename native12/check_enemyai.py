"""Check that the enemy AI code traced in 131072 (p1rec/enemy_ai_pass4.py) is the same in 1.2.

Each range is searched whole in the 1.2 code with branch and data addresses masked, so every register, field offset and
compared value must match. Needs both executables. Exits 1 when a range is missing; then read that code in 1.2."""
from sites import *
RANGES={'AI argument parser: empty = -1':(0x120a6a0,0x120a740),'art command 70':(0x12c7000,0x12c7100),'gambit command 80':(0x12a59e0,0x12a5ae0),
 'usable arts, cooldown':(0x1217340,0x1217560),'usable gambits, cooldown':(0x1217560,0x1217780),'cooldown count':(0x6e1700,0x6e17a0),
 'potion command 51':(0x122d9b0,0x122dac0),'potion HP limit':(0x1215050,0x12151a0),'battalion gambit: class on foot, command rank':(0x856f04,0x856fd0),
 'command rank raised for enemies':(0x6d3c64,0x6d3d60),'map row items replace the unit\'s own':(0x6d7c6c,0x6d7db4),'map row AI fields':(0x120b5c0,0x120b700)}
def find(a,b,lo,hi):
    want=a[lo:hi];n=len(want);at=np.arange(len(b)-n)
    for k in np.random.default_rng(1).permutation(n):
        at=at[b[at+k]==want[k]]
        if len(at)<2:break
    return [int(x) for x in at if np.array_equal(b[x:x+n],want)]
if __name__=='__main__':
    a,b=(anchors(normalize(text_segment(p))) for p in (old,native));bad=0
    for name,(lo,hi) in RANGES.items():
        hit=find(a,b,lo//4,hi//4);bad+=len(hit)!=1
        print('%-48s 0x%07x -> %s'%(name,lo,', '.join('0x%07x'%(4*x) for x in hit) or 'NOT FOUND'))
    print('not matched once:',bad);sys.exit(bool(bad))
