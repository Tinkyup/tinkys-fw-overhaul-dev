"""Stats page layout: add a 4th class-ability row L_Job03 under L_Job02 and move the rows below it down one pitch (48)."""
import struct,sys
sys.path.insert(0,'/home/claude/exefs'); import sarc,bflyt
ARC='/home/claude/layin/Common.arc'; NAME='blyt/Common_UnitInfoFull_Page00.bflyt'
def nm(b,p): return b[p+0xc:p+0x24].split(b'\0')[0].decode()
def patch(b):
    b=bytearray(b); secs=bflyt.sections(b)
    i=next(k for k,(m,p,sz) in enumerate(secs) if m=='prt1' and nm(b,p)=='L_Job02')
    m,p,sz=secs[i]; print('after L_Job02:',[(x[0],nm(b,x[1]) if x[0] in('prt1','pan1','ali1') else '') for x in secs[i+1:i+11]])
    assert secs[i+1][0]=='usd1' and secs[i+2][0]=='prt1' and nm(b,secs[i+2][1])=='L_Info_EquipSkill'
    sz=sz+secs[i+1][2]   # the row's user-data section goes with it
    y2=struct.unpack_from('<f',b,p+0x30)[0]; y1=struct.unpack_from('<f',b,secs[i-2][1]+0x30)[0]; pitch=y1-y2; assert pitch==48; print('pitch',pitch)
    # shift the following siblings (until the alignment pane ends)
    moved=[]
    for m2,p2,s2 in secs[i+1:]:
        if m2 in('pae1','pas1'): break
        if m2=='prt1':
            y=struct.unpack_from('<f',b,p2+0x30)[0]; struct.pack_into('<f',b,p2+0x30,y-pitch); moved.append((nm(b,p2),y,y-pitch))
    print(moved)
    new=bytearray(b[p:p+sz]); new[0xc:0x24]=b'L_Job03'.ljust(24,b'\0'); struct.pack_into('<f',new,0x30,y2-pitch)
    out=b[:p+sz]+new+b[p+sz:]
    struct.pack_into('<I',out,0xc,len(out)); struct.pack_into('<H',out,0x10,struct.unpack_from('<H',out,0x10)[0]+2)
    return bytes(out)
if __name__=='__main__':
    d=bytearray(open(ARC,'rb').read()); ents,doff,mult=sarc.parse(d)
    idx=next(k for k,e in enumerate(ents) if e[0]==NAME); n,h,s,e=ents[idx]
    nb=patch(bytes(d[s:e])); bflyt.tree(nb) if '-t' in sys.argv else None
    # append the new file at the end (0x100-aligned), repoint its SFAT entry, fix total size
    while len(d)%0x100: d.append(0)
    ns=len(d); d+=nb
    while len(d)%0x10: d.append(0)
    hl=struct.unpack_from('<H',d,4)[0]; ent=hl+12+16*idx
    assert struct.unpack_from('<I',d,ent)[0]==h
    struct.pack_into('<II',d,ent+8,ns-doff,ns-doff+len(nb)); struct.pack_into('<I',d,8,len(d))
    open('Common.arc','wb').write(d)
    e2,_,_=sarc.parse(bytes(d)); x=[q for q in e2 if q[0]==NAME][0]; assert bytes(d[x[2]:x[3]])==nb
    # every other file unchanged
    assert all(bytes(d[a[2]:a[3]])==open(ARC,'rb').read()[a[2]:a[3]] for a in ents[:50] if a[0]!=NAME)
    print('written',len(d),'new file at',hex(ns),len(nb))
