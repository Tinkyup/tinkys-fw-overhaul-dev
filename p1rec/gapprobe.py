import sys, os
sys.path[:0]=['/home/claude/exefs','/home/claude/p1rec']; os.chdir('/home/claude/exefs')
import gapasm, fwsw
G2=fwsw.make_gaps2(gapasm)
for lo in range(0x600000,0x1a00000,0x100000):
    g=G2(lo,lo+0xff000); print(hex(lo), len(g.G), sum(g.cap[a]-1 for a in g.G))
