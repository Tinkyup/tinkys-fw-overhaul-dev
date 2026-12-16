"""Rasterize original crest paths with librsvg, then use Lind's shading engine."""
import ctypes as c
from functools import lru_cache
from crest_art import ART
from lind import *
from vstyle import glow,paint
paths={i.split(' ',1)[0]:i.split(' ',1)[1].split('|') for i in ART.splitlines() if i}
palette=dict(zip("tobndivrgaumz",['teal','olive','blue','navy','dteal','indigo','brown','red','green','amber','aqua','magenta','azure']))
def fn(lib,n,out,*args):
    f=getattr(lib,n);f.restype=out;f.argtypes=args
    return f
lib=c.CDLL('librsvg-2.so.2');ca=c.CDLL('libcairo.so.2')
ptr=c.c_void_p;I=c.c_int
create=fn(lib,'rsvg_handle_new_from_data',ptr,c.c_char_p,c.c_size_t,ptr)
draw=fn(lib,'rsvg_handle_render_cairo',I,ptr,ptr)
release=fn(lib,'g_object_unref',None,ptr)
surface=fn(ca,'cairo_image_surface_create_for_data',ptr,ptr,I,I,I,I)
context=fn(ca,'cairo_create',ptr,ptr)
destroy=fn(ca,'cairo_destroy',None,ptr)
close=fn(ca,'cairo_surface_destroy',None,ptr)
@lru_cache(maxsize=128)
def glyph(piece):
    key,*p=piece.split(',')
    x,y,size,rot=(list(map(float,p))+[20,20,38,0][len(p):])
    d=(paths[key]+['',''])[:3]
    group=f'translate({x} {y}) rotate({rot}) scale({size/40} {abs(size)/40}) translate(-20 -20)'
    code=f'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 40 40"><g transform="{group}" fill-rule="evenodd">'
    for a,color in [(d[0],'white'),(d[2],'red'),(d[1],'black')]:
        if a:code+=f'<path fill="{color}" d="{a}"/>'
    def mask(parts):
        b=(code.split('<path')[0]+parts+'</g></svg>').encode()
        ar=np.zeros((320,320,4),np.uint8)
        s=surface(ar.ctypes.data,0,320,320,1280);cr=context(s);h=create(b,len(b),None)
        assert h and draw(h,cr)
        release(h);destroy(cr);close(s)
        return ar
    a=mask(f'<path fill="white" d="{d[0]}"/>')
    b=mask(code[code.index('<path'):])
    inside=a[:,:,3]>127
    return inside,inside&(b[:,:,2]>127),inside&(b[:,:,1]<128)
def grow(m,r=8):
    m=np.pad(m,r)
    return np.logical_or.reduce([m[r+i:r+i+320,r+j:r+j+320] for i,j in [(0,0),(r,0),(-r,0),(0,r),(0,-r),(r*2//3,r*2//3),(-r*2//3,-r*2//3),(r*2//3,-r*2//3),(-r*2//3,r*2//3)]])
def render(spec):
    col,*pieces=spec.split()
    main=np.zeros((320,320),bool);shade=main.copy();ghost=main.copy();st=main.copy()
    for q in pieces:
        op=q[0] if q[0] in '*+~-!' else ''
        outer,m,d=glyph(q[len(op):])
        if op=='~':ghost|=m;continue
        if op=='*':st|=m;continue
        if op=='-':main&=~m;continue
        if op!='+':main&=~grow(outer,13 if op!='!' else 17)
        shade=(shade&main)|d
        main|=m
    # Recessed lower-right facets, like the original miniature engravings.
    edge=main&~np.roll(main,(-9,-6),(0,1))
    deep=(shade&edge)|(main&(GY>34)&(GX>18))
    image=vicon(palette[col],main,shade|edge,ghost,st,bloom=.32,deep=deep)
    image[:,:,:3]*=(1-.07*down(shade&main)[:,:,None])
    return np.clip(np.rint(image),0,255).astype(np.uint8)
def sheet(images,scale,file,cols=16):
    bgc=np.array([32,30,42,255])
    grid=np.zeros((44*((len(images)+cols-1)//cols),cols*44,4),np.uint8)
    grid[:]=bgc
    for i,img in enumerate(images):
        y,x=divmod(i,cols);a=img[:,:,3:4]/255
        grid[y*44+2:y*44+42,x*44+2:x*44+42]=(img*a+bgc*(1-a)).astype(np.uint8)
    bc7view.png(str(file),grid.tolist(),scale)
