import struct,sys
sys.path.insert(0,'/home/claude/exefs'); import sarc
def get(arc,name):
    d=open(arc,'rb').read(); out,_,_=sarc.parse(d)
    for n,h,s,e in out:
        if n==name: return d[s:e]
def sections(b):
    assert b[:4]==b'FLYT'; hl=struct.unpack_from('<H',b,6)[0]; n=struct.unpack_from('<H',b,0x10)[0]
    p=hl; out=[]
    for i in range(n):
        m=b[p:p+4].decode(); sz=struct.unpack_from('<I',b,p+4)[0]; out.append((m,p,sz)); p+=sz
    return out
def tree(b,full=False):
    depth=0
    for m,p,sz in sections(b):
        if m in('pas1','grs1'): depth+=1; continue
        if m in('pae1','gre1'): depth-=1; continue
        if m in('pan1','pic1','txt1','prt1','wnd1','bnd1','cpt1','ali1','scr1'):
            fl,org,al,mag=struct.unpack_from('<4B',b,p+8); name=b[p+0xc:p+0x24].split(b'\0')[0].decode()
            tx,ty,tz,rx,ry,rz,sx,sy,w,h=struct.unpack_from('<10f',b,p+0x44)
            extra=''
            if m=='prt1':
                # parts: after pane(0x54): propCount u32, magnify 2f, props..., then name
                pc=struct.unpack_from('<I',b,p+0x54)[0]; o=p+0x54+12+pc*0x28; extra=' part='+b[o:b.index(b'\0',o)].decode()+' props=%d'%pc
            print('%s%s %-24s @%05x sz%4d pos(%g,%g) size(%g,%g) fl%02x%s'%('  '*depth,m,name,p,sz,tx,ty,w,h,fl,extra))
        elif full: print('  '*depth+m,hex(p),sz)
if __name__=='__main__':
    b=get(sys.argv[1],sys.argv[2]); print(len(b),[ (m,sz) for m,p,sz in sections(b) if m in('lyt1','txl1','fnl1','mat1','grp1','cnt1','usd1')][:12]); tree(b)
