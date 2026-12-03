import sys,json,struct,re
from collections import Counter,defaultdict
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude')
import fefw_core as core, fefw_save as fs
from wtype import wtype as _wt, iname
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); J=json.load(open(R+'job_ids.json',encoding='utf8')); S=json.load(open(R+'skill_ids.json',encoding='utf8'))
APPLY=len(sys.argv)>1 and sys.argv[1]=='apply'
sn=lambda i:(S.get('%08x'%i,{}).get('en') or S.get('%08x'%i,{}).get('jp') or '%08x'%i)
by_en=defaultdict(list); by_jp={}
for k,v in S.items():
    if v['en']: by_en[v['en']].append(int(k,16))
    by_jp[v['jp']]=int(k,16)
MANUAL={'Zalmoxis':'axe','Prototype V':'axe','Lakshashi':'sword','Long-Night Katara':'sword','Breidablik':'gauntlet','Bardiche':'axe','Sagaris':'axe','Mace':'axe','Ridersbane':'lance','Flyssa':'sword','Answerer':'sword','Zerberos':'gauntlet','Salamander':'gauntlet',"Smyrnos's Channels":'gauntlet'}
def wt(h):
    n=iname(h)
    for k,t in MANUAL.items():
        if n.startswith(k): return t
    return _wt(h)
# class -> (weapon set in listed order, movement)
CL={'Guardian':(['lance'],'foot'),'Forest Knight':(['bow'],'cav'),'Dreadnought':(['axe','lance'],'foot'),'Ranger':(['bow','sword'],'foot'),
 'War Monk':(['gauntlet'],'foot'),'Dragoon':(['axe','lance'],'fly'),'Warrior':(['gauntlet','axe','sword'],'foot'),'Bardinger':(['lance','sword'],'cav'),
 'Dancer':(['bow','sword'],'foot'),'Sniper':(['bow'],'foot'),'Elephant Rider':([],'cav'),'Great Knight':(['axe','lance'],'cav'),'Charioteer':(['bow'],'cav'),
 'Wing Soldier':(['lance','sword'],'fly'),'Ovate':(['black'],'foot'),'Caladrius':(['black'],'cav'),'Blacksmith':(['axe'],'foot'),'Bishop':(['white'],'foot'),
 'Shido':(['sword'],'foot'),'Cataphract':(['axe','lance'],'cav'),'The Trident':(['lance'],None),'The Blade':(['sword'],None),'The Avatar':(['magic'],None),
 'The Apsara':(['bow'],None),'The Eternal':(['magic'],None)}
FAIRE={'sword':'Swordfaire','lance':'Spearfaire','axe':'Axefaire','bow':'Bowfaire','gauntlet':'Fistfaire','black':'Black-Magic Mastery','white':'White-Magic Mastery'}
MOVE={'foot':'歩行移動術＋','cav':'騎兵移動術＋','fly':'飛行移動術＋'}
BLACK={'Fire','Bolganone','Thunder','Thoron','Wind','Cutting Gale','Excalibur','Blizzard','Ice Blade','Sagittae','Bolting'}
LVUP={'Cai':'Attack Formation','Tialla':"Tactician's Insight",'Peter':'Correct for Drift','Ultand':'Pray for Safety','Bertrand':'Go No Sen','Gaitz':'Flashing Fang',
 'Maxim':'Flickering Edge','Goliath':'Pin Down','Dante':'Dramatic Effect','Dietrich':'Bestial Impulse','Fabio':'Dark Secrets','Esmeralda':'Throwing Arm',
 'Mikaela':"Redblade's Will",'Orchel':'Harmonic Soul','Diego':'No Mercy','Loretta':'Peak Form','Seteth':'Pass Judgment','Ninae':"Spirits' Guidance",
 'Theodora':'Direct Hit','Bonaventure':'Additional Intel','Tobias':'All-Out Attack','Lilian':'Upper Hand','Lysander':'Accelerate','Talimun':'Winds of Victory',
 'Ursula':'Seize the Chance','Ludia':'Perception','Simon':"Devil's Luck",'Fianna':'Gift of Faith','Leda':'Improviso','Buccar':'Retaliatory Blow',
 'Sirocco':"Wind's Caprice",'Olympia':'Ardent Nosferatu','Mu':"Warrior's Blood",'Anatolia':'Continuum','Sha Lan':'Watchfulness','Nezha':'Never Stop',
 'Dadao':'Full Strength','Halvin':'Halt Advance','Hong Hua':'Amplify Magic','Troy':'Modified Weapon','Guzran':'Top Form','Yang Jie':'Robust Health',
 'Io':'Mounted Push','Peppe':"King's Majesty",'Noctula':'Attuned','Sofia':'Distant Healing','Catania':'Wind My Friend','Nydine':'At a Gallop',
 'Zarcone':'Vulgar Conduct','Majide':'Fear Nothing','Benditz':'Chariot Stagger','Inyoni':'Pierce','Jasmine':'Raging Counter','Alexandra':'Soar',
 'Nuzzuo':'Precision Strike','Kiroc':'Menace'}
NOPLUS={'Attack Formation','Go No Sen','Bestial Impulse','Direct Hit','Winds of Victory','Improviso'}
ARTS_RAW=open('/home/claude/arts.csv',encoding='utf8').read()
ART={}  # name -> (weapon, mt, hit, crit, rmax, cost)
w=None
for line in ARTS_RAW.splitlines():
    line=line.strip()
    if line.startswith('##'): w={'Axe':'axe','Bow':'bow','Gauntlet':'gauntlet','Spear':'lance','Sword':'sword'}[line[2:].strip()]; continue
    if not line: continue
    n,mt,hit,crit,rng,cost,src=line.split(',')
    if src!='Learned By' or mt=='-' : continue
    num=lambda s:int(s.replace('+','')) if s not in('-','') else 0
    rmax=int(re.findall(r'\d+',rng)[-1]) if re.findall(r'\d+',rng) else 1
    ART[n]=(w,num(mt),num(hit),num(crit),rmax,num(cost))
ALLART=set(ART)|{l.split(',')[0] for l in ARTS_RAW.splitlines() if ',' in l}
ARTW={}; _w=None
for line in ARTS_RAW.splitlines():
    if line.startswith('##'): _w={'Axe':'axe','Bow':'bow','Gauntlet':'gauntlet','Spear':'lance','Sword':'sword'}[line[2:].strip()]
    elif ',' in line: ARTW[line.split(',')[0]]=_w
BAD={'Saving Fist','Strike and Heal','Astra','War Master','Fierce Spear'}  # special-purpose / unclear numbers
raw=open('in/Auto','rb').read(); p=bytearray(core.unpack(raw)); f=core.SaveFile(p); us=f.units()
cnt=Counter(i for x in us for i in set(x.skill_lists[5]))
def h_en(name,learned=None):
    c=by_en.get(name,[])
    if learned:
        for h in c:
            if h in learned: return h
    return c[0] if c else None
plans=[]
for idx,x in enumerate(us):
    name=U['%08x'%x.person]['name']; cls=J['%08x'%x.klass]['en']; wset,mv=CL[cls]
    L=x.skill_lists; learned=list(L[5]); ls=set(learned); notes=[]
    its=core.unit_items(f,x); phys=[wt(i.id) for i in its if not i.magic]
    # primary weapon
    if wset==['magic']:
        ch=[iname(i.id) for i in its if i.magic and i.extra]
        prim='black' if sum(n in BLACK for n in ch)>=sum(n not in BLACK for n in ch) else 'white'
    elif not wset: prim=None
    elif len(wset)==1: prim=wset[0]
    else:
        votes=Counter()
        for i in L[0]:
            t=ARTW.get(sn(i))
            if t in wset: votes[t]+=1
        for k,v in FAIRE.items():
            if k in wset and h_en(v) in L[1]: votes[k]+=2
        first=True
        for it in its:
            if it.magic: continue
            t=wt(it.id)
            if t in wset: votes[t]+=2 if (first and it.extra) else 1
            if t: first=False
        prim=max(wset,key=lambda t:(votes[t],-wset.index(t)))
    if name=='Olympia': prim='white'
    ab=[]; add=[]
    def put(h,why=''):
        if h is None or h in ab or len(ab)>=5: return False
        ab.append(h)
        if h not in ls: add.append(h); ls.add(h)
        return True
    if prim: put(h_en(FAIRE[prim],ls))
    else: put(h_en('Elephant Vanguard',ls)); notes.append('class has no weapon type: no faire')
    put(by_jp['体格＋'])
    lv=LVUP.get(name)
    if lv:
        base=h_en(lv); jp=S['%08x'%base]['jp']
        h=by_jp.get(jp+'＋') if lv not in NOPLUS else None
        if lv in NOPLUS or h is None:
            if lv not in NOPLUS: notes.append('no + version in table, used base')
            h=base
        put(h)
    else: notes.append('no level-up ability known')
    if mv: put(by_jp[MOVE[mv]])
    role={'bow':'Marksmanship','black':'Overtake','white':'Barrier'}.get(prim,'Intercept')
    if cls=='Dancer': role='Special Dance'
    if name in ('Bonaventure','Nydine'): role='Black-Magic Mastery'
    put(h_en(role,ls))
    for fill in (['Hunter\'s Eye'] if prim=='bow' else [])+['Intercept','Great Counter','Resolute Stance']:
        if len(ab)<5: put(h_en(fill,ls))
    # ---- arts
    old0=list(L[0]); old3=list(L[3]); arts=[]
    def puta(h):
        if h is not None and h not in arts and len(arts)<5: arts.append(h)
    uniq=[i for i in learned if cnt[i]==1 and re.search(r'( Order$|^Teach | Stance$)',sn(i))]
    for i in uniq[:1]: puta(i)
    if prim in ('sword','lance','axe','bow','gauntlet'):
        cand=[(i,)+ART[sn(i)] for i in learned if sn(i) in ART and ART[sn(i)][0]==prim and sn(i) not in BAD and ART[sn(i)][2]>-30 and ART[sn(i)][1]>=0]
        if cand:
            puta(max(cand,key=lambda c:(c[2],c[3],-c[6]))[0])
            cheap=[c for c in cand if c[6]<=2 and c[6]>0]
            if cheap: puta(max(cheap,key=lambda c:c[2]+c[3]/10+c[4]/5)[0])
            rg=[c for c in cand if c[5]>=(3 if prim=='bow' else 2)]
            if rg: puta(max(rg,key=lambda c:(c[2],c[3]))[0])
            keep=[i for i in old0 if '指揮' in sn(i)]
            room=5-(1 if keep else 0)
            for c in sorted(cand,key=lambda c:-(c[2]+c[3]/10+c[4]/5)):
                if len(arts)>=room: break
                puta(c[0])
            for i in keep[:1]: puta(i)
        else: notes.append('no %s arts learned'%prim)
    else:
        for i in old0:
            if sn(i) not in ALLART: puta(i)
        for n in ('Draw Back','Swap','Resist Stance'):
            puta(h_en(n,ls) if h_en(n,ls) in set(learned) else None)
    cap=max(5,len(old0))
    for i in sorted(old0,key=lambda i:0 if ARTW.get(sn(i))==prim else 1):
        if len(arts)>=cap: break
        if i not in arts and (sn(i) not in ALLART or ARTW.get(sn(i))==prim): arts.append(i)
    extras=[i for i in old3 if i not in old0]
    new3=arts+[i for i in extras if i not in arts]
    plans.append((idx,name,cls,prim,ab,add,arts,new3,old0,list(L[1]),notes))
    print('%-11s %-14s %-8s'%(name,cls,prim),'| AB:',' / '.join(sn(i)+('*' if i in add else '') for i in ab))
    print(' '*37,'| ARTS:',' / '.join(sn(i) for i in arts) or '-', ('| NOTE: '+'; '.join(notes)) if notes else '')
if APPLY:
    for idx,name,cls,prim,ab,add,arts,new3,old0,old1,notes in reversed(plans):
        def cur(): 
            ff=core.SaveFile(p); return ff,ff.units()[idx]
        ff,u=cur()
        if add: p=bytearray(core.with_skill_list(ff,u,6,list(u.skill_lists[5])+add)); ff,u=cur()
        if list(u.skill_lists[1])!=ab: p=bytearray(core.with_skill_list(ff,u,2,ab)); ff,u=cur()
        if list(u.skill_lists[0])!=arts: p=bytearray(core.with_skill_list(ff,u,1,arts)); ff,u=cur()
        if list(u.skill_lists[3])!=new3: p=bytearray(core.with_skill_list(ff,u,4,new3))

    I=json.load(open(R+'item_ids.json',encoding='utf8')); ikeys=list(I); irow={int(k,16):n for n,k in enumerate(ikeys)}
    def iid(name):
        for k,v in I.items():
            if v['en']==name: return int(k,16)
        raise KeyError(name)
    def eqx(h):
        r=irow[h]; assert r<=532 or r>=637, (iname(h),r)
        return struct.pack('<HBBB3x',r if r<=532 else r+4,0,1,1)
    WSTAT={}
    for line in open('/home/claude/weapons.csv',encoding='utf8'):
        q=line.strip().split(',')
        if len(q)>=6 and q[2].isdigit(): WSTAT[q[0]]=(int(q[2]),int(q[5]))
    GENERIC=('Wooden','Bronze','Iron','Silver','Da Mina','Mini Bow','Short','Hand Axe','Javelin','Halberd','Pilum','Levin','Killing Edge','Zanbato','Greatsword','Hammer','Longbow','War Bow',"Hunter's Bow",'Horsekiller','Venin','Cleansing Blade','Whirlwind Blade','Shielding Axe','Smashing Axe','Dodge Gauntlets','Counter Gauntlets','Resistant Gauntlets','Chosen','Ridersbane','Glaive','Guandao','Ji','Mace','Bardiche','Sagaris','Flyssa','Jamadhars','Tempest Bow','Royal Sword','Dark Angela')
    def generic(h): return iname(h).startswith(GENERIC)
    def score(h):
        n=iname(h); m=re.match(r'(.*?)(?: \+(\d))?$',n); base,lv=m.group(1),int(m.group(2) or 0)
        st=WSTAT.get(base) or WSTAT.get({'Zerberos':'Zerberus',"Luludia's spear":"Lulu's Spear",'Evil ax verelheit':'Velheit'}.get(base,base))
        return (st[0]+lv-max(0,st[1]-10)) if st else 0
    def is_shield(h): n=iname(h); return n.endswith('Shield') or 'Ice Mirror' in n or n.startswith('Shield of')
    CONS=('Vulnerary','Concoction','Elixir','Pure Water')
    MAIN={'sword':'Silver Sword +3','lance':'Silver Spear +3','axe':'Silver Axe +3','bow':'Silver Bow +3','gauntlet':'Silver Gauntlets +3'}
    SEC={'sword':'Levin Sword +3','lance':'Pilum +3','axe':'Short Axe +3','bow':'Mini Bow +3'}
    ARMORED={'Guardian','Dreadnought','Great Knight','Cataphract','Elephant Rider','Charioteer'}
    loads=[]; DROPPED=[]
    import fefw_layer as _ly
    _st={}
    def storable(h):
        if h not in _st: _st[h]=bool(_ly.add_convoy_slot(bytearray(p),h,1))
        return _st[h]
    for idx,name,cls,prim,ab,add,arts,new3,old0,old1,notes in reversed(plans):
        ff=core.SaveFile(p); u=ff.units()[idx]; its=core.unit_items(ff,u)
        N=[core.Item(i.id,i.extra,False) for i in its if not i.magic]; M=[i for i in its if i.magic]
        before=[(i.id,i.extra) for i in N]; dropped=[]; added=[]
        wp=prim if prim in MAIN else None
        main=MAIN.get(wp); sec=SEC.get(wp)
        if name=='Olympia': wp='sword'; main='Levin Sword +3'; sec=None
        mv=CL[cls][1]
        KNOWN={'Wooden Shield','Bronze Shield','Iron Shield','Da Mina Shield','Silver Shield','Talisman Shield','Hexlock Shield',"Jura's Ice Shield",'Shield of Zephyrus','Magic Staff',"Order's Staff",'Healing Staff',"Archer's Ring",'Phantom Ring',"Hunter's Ring",'Goddess Ring',"Giant's Ring",'Gale Ring','Wander Gem','Victory Gem','Sacred Gem','Challenge Gem','Conflagrant Gem','Bolt Gem','Verdant Gem'}
        def is_equip(h):
            n=iname(h); return (not wt(h)) and (n in KNOWN or n.endswith((' Gem',' Ring',' Shield',' Staff',' Mask',' Rod',' Wand',' Stone',' Needle',' Rapture')) or n.startswith(('Cloth of','Shield of')))
        heavy=cls in ARMORED
        if name in ('Bonaventure','Nydine'): picks=['Magic Staff','Hexlock Shield']
        elif prim in('black','white') or name=='Olympia':
            picks=[('Magic Staff' if (prim=='black' or name=='Olympia') else 'Healing Staff'),'Hexlock Shield','Gale Ring']
        elif mv=='fly': picks=['Shield of Zephyrus','Gale Ring']
        elif heavy: picks=['Silver Shield',"Giant's Ring"]
        elif prim=='axe': picks=['Silver Shield',"Giant's Ring"]
        elif prim=='lance': picks=['Silver Shield','Gale Ring']
        else: picks=['Gale Ring','Da Mina Shield']      # sword / bow / gauntlet: speed first, light shield
        keep=[i for i in N if i.extra and is_equip(i.id) and iname(i.id) not in KNOWN]
        if name=='Dietrich': keep+= [i for i in N if iname(i.id)=='Sacred Gem']
        if name=='Ninae': keep+= [i for i in N if iname(i.id)=='Healing Staff']
        final=[iname(i.id) for i in keep[:2]]
        kind=lambda n:'shield' if is_shield(iid(n)) else 'other'
        for pk in picks:
            if len(final)>=2: break
            if pk in final or (kind(pk)=='shield' and any(kind(x)=='shield' for x in final)): continue
            if pk.endswith('Staff') and any(x.endswith((' Rod',' Staff',' Wand')) for x in final): continue
            final.append(pk)
        eqw=[i for i in N if i.extra and wt(i.id)]
        keep_named=bool(wp and eqw and wt(eqw[0].id)==wp and not generic(eqw[0].id))
        has=lambda nm: any(i.id==iid(nm) for i in N)
        # remove ordinary equipment that is being replaced
        nrem=0
        for i in list(N):
            if is_equip(i.id) and iname(i.id) in KNOWN and iname(i.id) not in final:
                nrem+=1
                N.remove(i); dropped.append(iname(i.id)); DROPPED.append(i.id)
        def room(low=False):
            if len(N)<6: return True
            if low: return False
            fresh=lambda i: iname(i.id) in added
            vict=[i for i in N if wt(i.id) and wt(i.id)!=wp and generic(i.id) and not fresh(i)]
            if not vict: vict=[i for i in N if iname(i.id).startswith(CONS)][1:]
            if not vict: vict=sorted([i for i in N if wt(i.id)==wp and generic(i.id) and not fresh(i)],key=lambda i:score(i.id))[:1] if wp else []
            import fefw_layer as _ly
            vict=[i for i in vict if storable(i.id)]
            if not vict:
                alt=[i for i in N if (wt(i.id) and generic(i.id) and not fresh(i)) and storable(i.id)]
                vict=sorted(alt,key=lambda i:(wt(i.id)==wp,score(i.id)))[:1]
            if not vict: return False
            N.remove(vict[0]); dropped.append(iname(vict[0].id)); DROPPED.append(vict[0].id); return True
        need=[x for x in final if not has(x)]
        order=need[:nrem]+([main] if main and not keep_named else [])+need[nrem:]+([main] if main and keep_named else [])+([sec] if sec else [])
        for wnm in order:
            if has(wnm): continue
            if room(low=(wnm==sec or (wnm==main and keep_named))):
                N.append(core.Item(iid(wnm),b'',False)); added.append(wnm)
        if wp:
            cands=[i for i in N if wt(i.id)==wp]
            if cands:
                best=eqw[0] if keep_named else max(cands,key=lambda i:score(i.id))
                for i in N:
                    if wt(i.id): i.extra=b''
                best.extra=eqx(best.id); N.remove(best); N.insert(0,best)
        for i in N:
            if is_equip(i.id): i.extra=b''
        done=set()
        for i in N:
            n=iname(i.id)
            if n in final and n not in done: i.extra=eqx(i.id); done.add(n)
        if [(i.id,i.extra) for i in N]!=before:
            p=bytearray(core.with_items(ff,u,N+M))
        loads.append((idx,name,[(i.id,i.extra.hex()) for i in N],added,dropped))
    json.dump(loads[::-1],open('loads.json','w'))
    import fefw_layer as layer
    moved=0; failed=[]
    for h in DROPPED:
        if layer.add_convoy_slot(p,h,1): moved+=1
        else: failed.append(iname(h))
    print('to convoy:',moved,'could not store:',failed)
    open('newpayload.bin','wb').write(p)
    import zstandard
    frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
    out=bytearray(raw[:0x124])+frame
    struct.pack_into('<I',out,0x100,len(out)-0x104); struct.pack_into('<I',out,0x108,len(frame))
    struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p))); struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
    open('out/Auto','wb').write(out)
    json.dump([(i,n,ab,add,arts,new3) for i,n,c,pr,ab,add,arts,new3,o0,o1,nt in plans],open('plan.json','w'))
    print('WROTE')
