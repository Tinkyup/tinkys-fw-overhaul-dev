"""Mars's special outfit CD_x04: the stripes that draw the two diamonds and the down arrow on each of the five belt
plates glow like the sun medallion (owner, 2026-12-23: "add glowing like the medal on the chest for the diamonds and
the down arrow shape on each plate", then "no i wanted on the stripes not this" about the raised shapes between them).

The dress material (Dress_ColorMaskEM) already carries EmissionColor and EmissionIntensity 5.5; the medallion glows
because its rays are 161 to 188 in CD_x04_EM. light() paints the same level into CD_x04_EM on the flat bands between
the plates' raised shapes, and the medallion ray's gold into CD_x04_BC on the same texels, so the red-orange emission
reads as the same orange instead of red on dark leather. The outlines come from the shapes painted in CD_x04_BC; the
raised shapes, their dark outlines and the punched holes stay as they were. Only the ASTC blocks that hold a changed
texel are re-encoded, in every mip; no size, offset, mesh or material changes.

light() is idempotent: a model that is already lit comes back unchanged."""
import numpy as np
import bfresw as B
from PIL import Image,ImageDraw

LIT=185              # CD_x04_EM level; the medallion's rays are 161..188 and its centre 195
GOLD=(251,212,128)   # CD_x04_BC, mean of the medallion's rays (254,226,146) and (248,197,110)
EDGE=1.              # texels kept dark next to the raised shapes: their engraved outline
# One row per plate, texels of the 4096 sheet. x: left, centre, right. Then four V lines as (y at the sides, y at the
# centre): bottom of the up arrow, top and bottom of the down arrow, top of the lower panel. Then the side triangles
# (apex x, top y, bottom y) left and right, and the two small diamonds (centre x, y, half width, half height).
PLATES=[
 ((1575,1602.0,1630),((2610.5,2584.7),(2651.4,2677.2),(2676.0,2696.2),(2693.4,2709.9)),((1590,2620,2643),(1616,2621,2641)),((1602.5,2617.0,6.0,7.0),(1602.5,2649.5,7.0,6.5))),
 ((1670,1693.0,1716),((2609.8,2589.3),(2648.2,2668.9),(2670.2,2689.4),(2686.6,2700.7)),((1682,2618,2641),(1704,2620,2640)),((1693.0,2614.5,6.0,6.0),(1693.0,2644.0,6.0,6.0))),
 ((1762,1786.2,1810),((2611.5,2591.7),(2653.6,2672.2),(2676.9,2695.6),(2691.5,2708.6)),((1775,2624,2642),(1798,2624,2642)),((1786.2,2617.5,6.5,6.5),(1786.2,2648.5,6.5,6.5))),
 ((1860,1882.3,1905),((2608.7,2587.7),(2647.6,2668.0),(2670.4,2688.2),(2685.7,2700.0)),((1870,2619,2639),(1894,2618,2641)),((1882.0,2613.5,6.0,6.0),(1882.0,2644.0,6.0,6.0))),
 ((1946,1973.7,2001),((2609.9,2585.5),(2652.2,2677.6),(2676.8,2696.8),(2695.2,2710.7)),((1960,2621,2643),(1986,2621,2644)),((1973.2,2617.5,6.5,6.5),(1973.2,2650.5,6.5,6.5)))]
BOX=(1536,2560,2048,2720)
SS=8

def polygons():
    """[(polygon, lit)] in drawing order: the bands, then the raised shapes inside them."""
    out=[];e=EDGE*1.4                                   # the V lines run at about 45 degrees
    for (l,c,r),(up,top,bot,low),tri,small in PLATES:
        for a,b in ((up,top),(bot,low)):
            out.append(([(l,a[0]+e),(c,a[1]+e),(r,a[0]+e),(r,b[0]-e),(c,b[1]-e),(l,b[0]-e)],True))
        for side,(x,y0,y1) in zip((l-1,r+1),tri):
            d=e if side<x else -e
            out.append(([(side,y0-e),(x+d,(y0+y1)/2),(side,y1+e)],False))
        for x,y,w,h in small:out.append(([(x-w-e,y),(x,y-h-e),(x+w+e,y),(x,y+h+e)],False))
    return out

def mask(shape):
    """Coverage 0..1 of the bands on the full sheet, antialiased."""
    x0,y0,x1,y1=BOX
    im=Image.new('L',((x1-x0)*SS,(y1-y0)*SS));draw=ImageDraw.Draw(im)
    for p,on in polygons():draw.polygon([((x-x0)*SS,(y-y0)*SS) for x,y in p],255 if on else 0)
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

def _textures(raw):
    _,o,n=B.bfres_bntx(raw);bx=B.bntx_parse(raw[o:o+n])
    return bx,{t.name.decode():t for t in bx['texs']},raw[o:o+n]

def lit(raw):
    """Lowest CD_x04_EM level over the fully covered band texels."""
    t=_textures(raw)[1]['CD_x04_EM']
    return int(B.astc_decode(B.level_blocks(t,0),False)[:,:,0][mask((t.h,t.w))>.99].min())

def light(raw):
    """(new bytes, {texture: blocks re-encoded per mip})."""
    bx,T,blob=_textures(raw)
    if lit(raw)>120:return raw,{}
    assert B.bntx_build(bx)==blob
    m=mask((4096,4096));done={}
    for name,colour in (('CD_x04_EM',(LIT,)*3),('CD_x04_BC',GOLD)):
        T[name].data,done[name]=_paint(T[name],colour,m)
    return B.bfres_replace_bntx(raw,B.bntx_build(bx)),done

def check(before,after):
    """Asserts: same size; nothing outside the texture file changed (meshes included); only EM and BC differ, in
    blocks at the bands (level 0); every band is lit and nothing beside them. Returns the number of lit texels."""
    assert len(before)==len(after)
    _,o,n=B.bfres_bntx(before);assert B.bfres_bntx(after)[1:]==(o,n)
    assert before[:o]==after[:o] and before[o+n:]==after[o+n:];m=mask((4096,4096))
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
