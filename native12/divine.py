"""Native 1.2 battle dress. Author private skinned models and matching materials."""
from tables12 import *
from divine_roster import looks
from braids import mv,skl
import bfresw as B
import zlib,numpy as np
from PIL import Image
import armour

def path(k,e):return f'romfs/Character/CD/{k}/CD_{k}.{e}.zst'
extra={path(k,e) for k,*_ in looks for e in ('bfres','matb')}
def read(out,rel):
    return decode(next(d/rel for d in (out,native,old,base) if (d/rel).exists()).read_bytes())
def emission(out,weapon):
    mb=B.matb_parse(read(out,f'romfs/Character/W/{weapon}/{weapon}.matb.zst'))
    [rgb]=[v for m in mb['mats'] for p,v,_ in m['params'] if p==b'EmissionColor']
    return rgb

def livery(k,b,c):
    # Atlas coordinates on a 512-unit grid. Keep engraving and occlusion
    # from the class weave, including unmasked gilding, skin and lining.
    y,x=np.ogrid[:b.shape[0],:b.shape[1]]
    y=y.astype('f')/4;x=x.astype('f')/4
    red,green,blue=c[:,:,:3].transpose(2,0,1)/np.float32(255)
    rgb=b[:,:,:3].astype('f')
    light=(rgb@np.array([.30,.59,.11],dtype='f'))/160
    def dye(mask,color):
        a=np.minimum(1,mask)[:,:,None]
        col=np.array(list(bytes.fromhex(color)),'f')
        rgb[:]+=a*(light[:,:,None]*col-rgb)
    if k=='x04':
        dye(green,'502735')
        dye(green*(x<159)*(y<308),'d56a48')
        dye(green*(x>=159)*(x<350)*(y<307),'233650')
        dye(green*(x<211)*(y>=309)*(y<418),'a44032')
        dye(red,'c77938')
        dye(red*(x<160)*(y>230),'801c28')
        # Crossed bands echo the indigo cloak and olive selvedge.
        band=y-.29*abs(x-82)
        skirt=green*(x<159)*(y<253)
        for lo,hi,h in [(194,218,'273a54'),(195,197,'f6c476'),(205,211,'78804a'),(215,218,'ffcc76')]:
            dye(skirt*(band>=lo)*(band<hi),h)
        # Eight-point solar boss at the chest fastening.
        u=x-170.5;v=y-142.5
        r=np.hypot(u,v)
        dye(r<8,'702931')
        dye(r<5+2.8*np.cos(8*np.arctan2(v,u)),'ffcc64')
        dye(r<2.3,'ff7240')
    elif k=='x07':
        dye(red,'214e56');dye(blue,'a63a67');dye(green,'99d1c1')
        tips=green*(y>397)*(x<322)
        dye(tips*np.clip((y-429)/54,0,1),'20595c')
        dye(tips*(y>=483),'e891ae')
        dye(green*(y<220),'31686d')
        dye(red*(x>290)*(y<140),'447e81')
        # Rose heart repeats between gold quills.
        for cx,cy in [(12,470),(34,472),(55,471),(77,468),(102,467),(126,463),(148,462),(170,463),(192,465),(214,468),(235,471),(258,474),(279,472),(302,474)]:
            sl=np.s_[int(cy-10)*4:int(cy+10)*4,int(cx-9)*4:int(cx+9)*4]
            u=(x[:,sl[1]]-cx)/5;v=(cy-y[sl[0]])/6
            a=(u*u+v*v-1)**3-u*u*v**3
            ink=(a<0)&(a>-.34)&(tips[sl]>.5)
            rgb[sl][ink]=[245,147,177]
    else:
        dye(green,'583655');dye(red,'ecdfc4')
        cloak=green*(x<197)*(y<149)
        dye(cloak,'e5e0cf')
        band=y-.39*(96-abs(x-96))
        for lo,hi,h in [(40,55,'573354'),(43,45,'bf9048'),(51,54,'ffdd89'),(58,60,'a87a38'),(75,140,'53304f')]:
            dye(cloak*(band>=lo)*(band<hi),h)
        bib=green*(x<121)*(y>150)*(y<251)
        band=y+.46*abs(x-63)
        dye(bib*(band>216)*(band<222),'f2c47a')
        dye(bib*(band>228)*(band<230),'c08d47')
        gem=abs(x-63)+.60*abs(y-205)
        dye(bib*(gem<9),'ffdc83')
        dye(bib*(gem<7),'385bdc')
        dye(bib*(gem<3),'95d5ff')
    b[:,:,:3]=rgb.clip(0,255).astype('uint8')

def embroidery(k,tag,fabric):
    """Matching painted, metal and emissive threads on the fitted panels."""
    for j,(x0,y0,x1,y1) in enumerate(armour.cloth[k]):
        # Pad every island before generating mip levels.
        region=fabric[4*y0-12:4*y1+12,4*x0-12:4*x1+12]
        v,u=np.indices(region.shape[:2],dtype='f')
        u=2*np.clip((u-12)/(4*(x1-x0)),0,1)-1
        v=np.clip((v-12)/(4*(y1-y0)),0,1)
        if tag==b'NM':
            region[:]=128
            continue
        a=abs(u)
        rgb=np.empty_like(region)
        def paint(mask,color,metal=False,em=0):
            if tag==b'BC':value=[*bytes.fromhex(color),255]
            elif tag==b'MU':value=[155,95,250,255] if metal else [0,158,255,255]
            elif tag==b'EM':value=[em,em,em,255]
            else:raise ValueError(tag)
            rgb[mask]=value
        def gilt(mask):paint(mask,'efbd69',True)
        if k=='x04':
            paint(...,'223657' if not j else '681f32')
            if not j:
                # Solar rosette and swaying lines follow the diagonal hem.
                wave=v+.075*np.cos(4*u)
                paint(wave>.64,'152542')
                paint((wave>.67)&(wave<.76),'87363a')
                gilt((abs(wave-.66)<.009)|(abs(wave-.77)<.013))
                gilt(abs(wave-.855+.038*np.cos(12*np.pi*u))<.009)
                h=(u-.16)*1.4
                t=(v-.468)*2.18+.42*h
                r=np.hypot(h,t)
                angle=np.arctan2(t,h)
                gilt((abs(r-(.236-.095*abs(np.sin(4*angle))))<.012)&(r>.129))
                gilt((abs(r-.123)<.01)|(abs(r-.067)<.008))
                gilt((abs(np.sin(4*angle))<.17)&(r<.2)&(r>.126))
                paint(r<.045,'ffa449',True,130)
                gilt(v>.958)
            else:
                paint(a>.62,'253853')
                gilt((a>.88)|(abs(a-.61)<.046))
                diamond=a+.96*abs(((v*4)%1)-.5)
                gilt(abs(diamond-.48)<.046)
                paint(diamond<.17,'ff8d4f',True,85)
        elif k=='x06':
            paint(...,'462740')
            if not j:
                # Echo the paired golden Vs of the hood and mantle.
                paint(a>.68,'ede5d3')
                gilt((a>.93)|(abs(a-.68)<.044)|(v>.974))
                gilt((abs(v+.18*a-.38)<.018)|(abs(v+.18*a-.95)<.017))
                h=u*.225
                t=v-.608
                r=np.hypot(h,t)
                gilt((abs(r-.16)<.008)|(abs(r-.144)<.004))
                gilt(abs(abs(h)+.64*abs(t)-.094)<.009)
                paint(abs(h)+.64*abs(t)<.066,'46619d')
                paint(abs(h)+.64*abs(t)<.031,'9ee0ed',True,80)
                gilt((abs(abs(t)-.13-.57*abs(h))<.006)&(a<.68))
                gilt((abs(abs(t)-.21-.30*abs(h))<.006)&(a<.68))
                gilt((a<.035)&(abs(t)>.196))
            else:
                paint(a>.78,'f6edd9')
                gilt((a>.94)|(abs(a-.78)<.034)|(v>.932)|(v<.056))
                line=v+.21*a
                gilt((abs(line-.35)<.026)|(abs(line-.78)<.019))
                h=a+abs(v-.54)*.93
                gilt(h<.235)
                paint(h<.17,'46619d')
                paint(h<.085,'9ee0ed',True,100)
        else:
            paint(...,'193c47')
            phase=14*np.pi*u
            scallop=v-.16*np.cos(phase)
            paint(scallop>.42,'306467')
            paint(scallop>.52,'3f8480')
            paint(scallop>.65,'59998e')
            gilt((abs(scallop-.52)<.018)|(v>.969)|(v<.045))
            leaf=((7*u+.5)%1-.5)
            gilt((abs(leaf)<.016)&(v>.45))
            h=leaf*4.9
            t=(.49-v)*7
            heart=(h*h+t*t-1)**3-h*h*t**3
            paint(heart<0,'d06386')
            paint((heart<0)&(heart>-.25),'ee9faf',True,48)
        if tag==b'BC':
            light=.925+.063*np.cos(u*12.57)+.038*np.cos(u*31.4+v*3.1)
            rgb[:,:,:3]=np.clip(rgb[:,:,:3]*light[:,:,None],0,255)
        region[:]=rgb

def mantle(k,original):
    # Back-facing islands only. Keep the existing weave, shadows and lining.
    if k=='x07':
        # Pick out the existing raised cross-laces between the necklace
        # and the chest flower. Taper to teal where the braids pass over.
        for lo,hi,center in [(19.6,23.3,356),(32.7,36.3,356),
                             (16.5,19.2,362),(29.5,32.3,362)]:
            strip=original[round(4*lo):round(4*hi),4*(center-23):4*(center+23),:3]
            v,u=np.mgrid[-1:1:complex(len(strip)), -1:1:complex(strip.shape[1])]
            edge=np.clip((.93-abs(u))*4,0,1)[...,None]
            gold=np.array([247,194,113])*(.78+.22*np.cos(v*np.pi))[...,None]
            strip[:]=strip*(1-edge)+edge*gold
        return
    b=original[:,:,:3]
    y,x=np.ogrid[:2048,:2048]
    x=x.astype('f')/4
    y=y.astype('f')/4
    if k=='x04':
        # Repeat the pendant as a rayed disk inside the indigo V.
        u=1.269*(x-138)-.146*(y-125)
        v=y-125-.2504*(x-138)
        r=np.hypot(u,v)
        # Use the personal medallion's engraved rays on the final drape.
        disk=r<29
        b[disk]=b[((351+v[disk]*1.26)*4).astype(int),((237+u[disk]*1.26)*4).astype(int)]
        b[abs(r-31)<.65]=[222,164,82]
        b[(abs(u)<.85)&(r>31)&(r<45)]=[226,164,86]
        b[(abs(u)+abs(abs(v)-45)<3)]=[245,199,109]
    else:
        # A double arch frames the long personal stripe, carrying the
        # Eternal's paired arcs across the shortened white cloak.
        u=abs(x-118)
        r=np.hypot(u,(y-258)*.68)
        panel=(y>168)&(y<352)&(u<78)
        stroke=panel&((abs(r-51)<2.6)|(abs(r-59)<1.4))
        b[stroke]=[194,145,71]
        b[panel&(r>53)&(r<58)]=[78,47,78]
        drop=abs(u-55)+abs(y-258)*.67
        b[drop<13]=[218,170,99]
        b[drop<9]=[77,43,75]
        b[drop<5]=[83,136,183]

def atlas(d,other,k,a):
    def parse(raw):
        _,p,n=B.bfres_bntx(raw)
        return B.bntx_parse(raw[p:p+n])
    bx=parse(d)
    personal={t.name[-2:]:t for t in bx['texs'] if t.name.startswith(b'CD_')}
    donor={t.name[-2:]:t for t in parse(other)['texs']}
    def top(t):return B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406).copy()
    coat=top(donor[b'BC'])
    livery(k,coat,top(donor[b'CM']))
    for tag in (b'BC',b'MU',b'NM',b'EM',b'CM'):
        t=personal.get(tag)
        if t is None:
            t=donor[tag]
            t.name=a.encode()+b'_'+tag
            bx['texs'].append(t);bx['order'].append(t.name)
        if tag==b'CM':
            for lv in range(t.mips):
                w,h,W,H,_=B.level_geom(t,lv)
                t.data=B.put_level_blocks(t.data,t,lv,np.broadcast_to(np.array([252,253]+[255]*6+[0]*6+[255,255],'u1'),(H,W,16)))
            continue
        original=top(t)
        if tag==b'BC':mantle(k,original)
        if tag==b'EM':original[:,:,:3]=0
        extra=coat if tag==b'BC' else top(donor[tag])
        embroidery(k,tag,extra)
        assert original.shape==extra.shape==(2048,2048,4)
        im=Image.fromarray(np.vstack((original,extra)))
        for lv in range(t.mips):
            w,h,W,H,_=B.level_geom(t,lv)
            pix=np.asarray(im.resize((w,h),Image.Resampling.BOX))
            blocks=B.astc_encode(np.pad(pix,((0,8*H-h),(0,8*W-w),(0,0)),mode='edge'),t.fmt==0x3406,quality='-fast')
            t.data=B.put_level_blocks(t.data,t,lv,blocks)
    bx['texs'].sort(key=lambda t:t.name)
    # bfresw expects the model dictionary writer, not the table module.
    saved=sys.modules.get('resdic')
    try:
        sys.modules['resdic']=mv.resdic
        return bytearray(B.bfres_replace_bntx(d,B.bntx_build(bx)))
    finally:sys.modules['resdic']=saved

def model(out,look):
    k,src,pid,weapon,bone=look
    orig='0'+k[1:]
    data,m,other,mat=[read(out,path(id_,e)) for id_ in (orig,src) for e in ('bfres','matb')]
    glow=emission(out,weapon)
    dst=work/'atelier/Mods'
    stamp=dst/(k+'.sha')
    token=sha(data+m+other+mat+bytes(str(glow),'ascii')+b''.join(Path(__file__).with_name(n+'.py').read_bytes().replace(b'\r',b'') for n in ('divine','armour','divine_roster')))
    files=[dst/path(k,e) for e in ('bfres','matb')]
    if stamp.exists() and stamp.read_text()==token and all(p.exists() for p in files):return files
    assert {bone,'Jnt_C_Spine1'}<={r['name'] for r in skl.bones(data)[0]}
    a,b='CD_'+orig,'CD_'+k
    d=armour.combine(k,data,other)
    d=atlas(d,other,k,a)
    mv.rename(d,a.encode(),b.encode())
    i=m.index(struct.pack('<I',zlib.crc32(a.encode())))
    mv.LO[a]=struct.unpack_from('<I',m,i-4)[0]
    mv.SRCNAME[b]=a
    before,after=mv.texkey(a),mv.texkey(b)
    assert m.count(before)==3 and m[-56:].startswith(b'blend')
    mb=B.matb_parse(m[:-56])
    dress=B.matb_parse(mat)['mats'][1]
    assert B._cs(dress['name'])==B._cs(mb['mats'][1]['name'])==b'Mat_Dress'
    params={p:v for p,v,_ in dress['params']}
    params[b'EmissionColor'][:]=glow
    if b'DissolveEdgeColor' in params:params[b'DissolveEdgeColor'][:3]=glow
    dress['texs']=[B.matb_tex_entry(B.I(e,0),b.encode()+b'_'+B._cs(e[4:])[-2:],after) for e in dress['texs']]
    mb['mats'][1]=dress
    for j,e in enumerate(mb['mats'][0]['texs']):
        if e[44:48]==before[:4]:mb['mats'][0]['texs'][j]=e[:44]+after[:4]+e[48:]
    new=B.matb_build(mb)+m[-56:]
    assert new.count(after)==5 and a.encode() not in d+new
    assert len(B.bfres_shapes(d))==len(B.bfres_shapes(data))
    for f,payload in zip(files,[bytes(d),new]):
        f.parent.mkdir(exist_ok=True,parents=True)
        f.write_bytes(zstandard.ZstdCompressor(level=8).compress(payload))
        assert decode(f.read_bytes())==payload
    stamp.write_text(token)
    return files

if __name__=='__main__':
    for look in looks:print(model(work/(work/'latest.txt').read_text().strip()/'Mods',look))
