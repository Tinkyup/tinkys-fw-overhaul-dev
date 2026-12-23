"""Mars's special outfit CD_x04: the two diamonds and the down arrow on each of the five belt plates glow like the
sun medallion (owner, 2026-12-23: "add glowing like the medal on the chest for the diamonds and the down arrow
shape on each plate").

The dress material (Dress_ColorMaskEM) already carries EmissionColor and EmissionIntensity 5.5; the medallion glows
because its rays are 161 to 188 in CD_x04_EM. light() paints the same level into CD_x04_EM on the plates' own
inlays, and the medallion ray's gold into CD_x04_BC on the same texels, so the red-orange emission reads as the same
orange instead of red on dark leather. The outlines come from the plates' painted inlays in CD_x04_BC. Only the ASTC
blocks that hold a changed texel are re-encoded, in every mip; no size, offset or material changes.

Each inlay has a real hole punched through its middle (8 of the diamond's 13 texels), which would leave only a thin
lit ring. fill() closes the hole of the two diamonds and of the arrow in every detail level that has it, with the
rim's own vertices, in index slots that mars_sash.cut() left degenerate. The hole under the arrow stays open.

light() is idempotent: a model that is already lit comes back unchanged."""
import collections
import numpy as np
import armour as A
import bfresw as B
import mars_sash
from PIL import Image,ImageDraw

LIT=185              # CD_x04_EM level; the medallion's rays are 161..188 and its centre 195
GOLD=(251,212,128)   # CD_x04_BC, mean of the medallion's rays (254,226,146) and (248,197,110)
GROW=.6              # texels, so that the lit shape reaches the middle of the engraved outline
# One row per plate, texels of the 4096 sheet: two diamonds (centre x, y, half width, half height) and the arrow
# (left, centre, right x; top y at sides and centre; bottom y at sides and centre).
PLATES=[
 ((1602.5,2617.0,6.0,7.0),(1602.5,2649.5,7.0,6.5),(1575,1602.0,1630,2651.4,2677.2,2676.0,2696.2)),
 ((1693.0,2614.5,6.0,6.0),(1693.0,2644.0,6.0,6.0),(1670,1693.0,1716,2648.2,2668.9,2670.2,2689.4)),
 ((1786.2,2617.5,6.5,6.5),(1786.2,2648.5,6.5,6.5),(1762,1786.2,1810,2653.6,2672.2,2676.9,2695.6)),
 ((1882.0,2613.5,6.0,6.0),(1882.0,2644.0,6.0,6.0),(1860,1882.5,1905,2647.6,2668.0,2670.4,2688.2)),
 ((1973.2,2617.5,6.5,6.5),(1973.2,2650.5,6.5,6.5),(1946,1973.8,2001,2652.2,2677.6,2676.8,2696.8))]
BOX=(1536,2560,2048,2720)
SS=8

def polygons():
    out=[]
    for a,b,(l,c,r,ts,tc,bs,bc) in PLATES:
        for x,y,w,h in (a,b):
            w+=GROW*1.4;h+=GROW*1.4
            out.append([(x-w,y),(x,y-h),(x+w,y),(x,y+h)])
        out.append([(l-GROW,ts-GROW),(c,tc-GROW),(r+GROW,ts-GROW),(r+GROW,bs+GROW),(c,bc+GROW),(l-GROW,bs+GROW)])
    return out

def mask(shape):
    """Coverage 0..1 of the inlays on the full sheet, antialiased."""
    x0,y0,x1,y1=BOX
    im=Image.new('L',((x1-x0)*SS,(y1-y0)*SS));draw=ImageDraw.Draw(im)
    for p in polygons():draw.polygon([((x-x0)*SS,(y-y0)*SS) for x,y in p],255)
    a=np.asarray(im,np.float32).reshape(y1-y0,SS,x1-x0,SS).mean((1,3))/255
    out=np.zeros(shape,np.float32);out[y0:y1,x0:x1]=a
    return out

def _down(a,lv):
    s=1<<lv;h,w=a.shape[0]//s,a.shape[1]//s
    return a[:h*s,:w*s].reshape(h,s,w,s,-1).mean((1,3)) if h and w else None

def _paint(t,colour,m):
    """New data bytes for texture t with colour blended in by m; per mip only blocks with a changed texel."""
    srgb=t.fmt==0x3406;old=None;data=t.data;count=[]
    x0,y0,x1,y1=0,2048,2048,4096          # mip deltas are taken over the sheet's lower left quarter
    for lv in range(t.mips):
        blocks=B.level_blocks(t,lv).copy();a=B.astc_decode(blocks,srgb)
        if lv==0:
            old=a[y0:y1,x0:x1,:3].astype(np.float32);k=m[y0:y1,x0:x1,None]
            new=old*(1-k)+np.array(colour,np.float32)*k
        delta=_down(new-old,lv)
        if delta is None or y0>>lv<1:break
        full=np.zeros(a.shape[:2]+(3,),np.float32)
        full[y0>>lv:(y0>>lv)+delta.shape[0],:delta.shape[1]]=delta
        h,w=blocks.shape[:2]
        ch=(np.abs(full)>.5).any(2).reshape(h,8,w,8).any((1,3))
        if not ch.any():break
        ys,xs=np.nonzero(ch);img=a.copy()
        img[:,:,:3]=np.clip(np.rint(a[:,:,:3]+full),0,255)
        tiles=img.reshape(h,8,w,8,4).transpose(0,2,1,3,4)[ys,xs]            # n,8,8,4
        strip=tiles.transpose(1,0,2,3).reshape(8,-1,4)
        blocks[ys,xs]=B.astc_encode(strip,srgb)[0]
        data=B.put_level_blocks(data,t,lv,blocks);count.append(len(ys))
    return data,count

def holes(d):
    """[(index offset, base vertex, index array, rim loops)] per detail level of the dress: the open rims on the
    plates' front faces that lie inside a lit inlay, each as an ordered vertex loop."""
    m=mask((4096,4096));out=[]
    for i,nm,l,off,n,o,_ in mars_sash.levels(d):
        if '_Dress__' not in nm:continue
        uv=A.uv(A.vert(d,i)).astype(float)*4096
        idx=np.frombuffer(d,'<u2',n,off).astype(int).reshape(-1,3);t=idx[mars_sash._live(idx)]+o
        q=uv[t];x0,y0,x1,y1=BOX
        t=t[((q[:,:,0]>x0)&(q[:,:,0]<x1)&(q[:,:,1]>y0)&(q[:,:,1]<y1+40)).any(1)]
        edges=[(int(f[a]),int(f[(a+1)%3])) for f in t for a in range(3)]
        seen=collections.Counter(tuple(sorted(e)) for e in edges)
        nxt=dict(e for e in edges if seen[tuple(sorted(e))]==1);rims=[]
        while nxt:
            s=next(iter(nxt));loop=[s];c=nxt.pop(s)
            while c!=s and c in nxt:loop.append(c);c=nxt.pop(c)
            x,y=np.rint(uv[loop].mean(0)).astype(int)
            if c==s and 3<=len(loop)<=6 and np.ptp(uv[loop],axis=0).max()<14 and m[y,x]>.9:rims.append(loop)
        out.append((off,o,idx,rims))
    return out

def fill(raw):
    """(new bytes, rims closed per detail level)."""
    d=bytearray(raw);count=[]
    for off,o,idx,rims in holes(raw):
        free=list(np.flatnonzero(~mars_sash._live(idx)));new=idx.copy();done=0
        for loop in rims:
            v=[q-o for q in loop[::-1]]                 # against the rim's own direction: same facing as the plate
            tris=[(v[0],v[j],v[j+1]) for j in range(1,len(v)-1)]
            if len(tris)>len(free):break
            for tri in tris:new[free.pop(0)]=tri
            done+=1
        d[off:off+6*len(new)]=new.ravel().astype('<u2').tobytes();count.append((done,len(rims)))
    return bytes(d),count

def _textures(raw):
    _,o,n=B.bfres_bntx(raw);bx=B.bntx_parse(raw[o:o+n])
    return bx,{t.name.decode():t for t in bx['texs']},raw[o:o+n]

def lit(raw):
    """Lowest CD_x04_EM level over the fully covered inlay texels."""
    t=_textures(raw)[1]['CD_x04_EM']
    return int(B.astc_decode(B.level_blocks(t,0),False)[:,:,0][mask((t.h,t.w))>.99].min())

def light(raw):
    """(new bytes, {texture: blocks re-encoded per mip, 'holes': (closed, found) per detail level})."""
    bx,T,blob=_textures(raw)
    if lit(raw)>120:return raw,{}
    assert B.bntx_build(bx)==blob
    m=mask((4096,4096));done={}
    for name,colour in (('CD_x04_EM',(LIT,)*3),('CD_x04_BC',GOLD)):
        T[name].data,done[name]=_paint(T[name],colour,m)
    raw,done['holes']=fill(raw)
    return B.bfres_replace_bntx(raw,B.bntx_build(bx)),done

def check(before,after):
    """Asserts: same size; outside the texture file only index slots that were degenerate changed, and the new
    triangles lie on the lit inlays and face the plates' way; only EM and BC differ, in blocks at the inlays (level
    0); every inlay is lit. Returns the number of lit texels."""
    assert len(before)==len(after)
    _,o,n=B.bfres_bntx(before);assert B.bfres_bntx(after)[1:]==(o,n)
    patched=bytearray(before);m=mask((4096,4096))
    for i,nm,l,off,cnt,base,_ in mars_sash.levels(before):
        if '_Dress__' not in nm:continue
        x,y=(np.frombuffer(q,'<u2',cnt,off).astype(int).reshape(-1,3) for q in (before,after))
        ch=(x!=y).any(1);assert not (ch&mars_sash._live(x)).any()
        vb=A.vert(before,i);t=y[ch]+base;p=A.coords(vb)[t].astype(float)
        c=(A.uv(vb)[t].astype(float).mean(1)*4096).astype(int)
        assert (m[c[:,1],c[:,0]]>.9).all()
        raw=vb[:,28:32].copy().view('<u4').ravel()[t]
        nrm=(((raw[...,None]>>np.array([0,10,20]))+512)%1024-512)/511.
        face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        assert ((nrm*face[:,None]).sum(2)>0).all()
        patched[off:off+2*cnt]=after[off:off+2*cnt]
    assert patched[:o]==after[:o] and before[o+n:]==after[o+n:]
    a,b=_textures(before)[1],_textures(after)[1]
    near=(m>0).reshape(512,8,512,8).any((1,3))
    for k in a:
        if k not in ('CD_x04_EM','CD_x04_BC'):assert a[k].data==b[k].data,k;continue
        d=(B.level_blocks(a[k],0)!=B.level_blocks(b[k],0)).any(2)
        assert d.any() and not (d&~near).any(),k
    assert lit(after)>120
    g=B.astc_decode(B.level_blocks(b['CD_x04_EM'],0),False)[:,:,0]
    assert g[BOX[1]:BOX[3],BOX[0]:BOX[2]][m[BOX[1]:BOX[3],BOX[0]:BOX[2]]==0].max()<60
    return int((m>.5).sum())
