"""Part 3 saves: Cai and Theodora keep a mount equipped in their unit record (from the Part 2 clear data), but the
party's mount list only holds the mounts of units that have formally joined, so the two arrive at the Dagda battle on
foot. Their equipped mount is added to the party mount list (and to the restart snapshots' copies of it), owner =
their unit number, exactly as the game stores a joined unit's mount (Klapka's entry is the model)."""
import sys,struct,os,shutil,re
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude/work72')
import fefw_core as core
h=core.id_hash; LORDS={h('PID_カイ'):'Cai',h('PID_セオドラ'):'Theodora'}
RN={core.fnv1_64(m):m.decode() for m in set(re.findall(rb'RID_[^\x00]{1,40}',open('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin','rb').read()))}
CAP=core.RIDE_CAPACITY
def blob_ride(p,u):
    """the mount record inside a unit record (last ride record found in it)"""
    best=None
    for k in RN:
        j=p.find(struct.pack('<Q',k),u.start,u.end)
        while j!=-1:
            r,_=core.Ride.read(p,j-1,u.end)
            if r and r.owner: best=r
            j=p.find(struct.pack('<Q',k),j+1,u.end)
    return best
def lists(f):
    """start of every party-style mount list (capacity CAP) outside unit records and outside the clear data"""
    p=f.payload; gu=f.block('GameUserData'); out=[]; hd=b'\x00'+struct.pack('<H',CAP); j=p.find(hd)
    while j!=-1:
        at=j-4
        if not (gu.start<=at<gu.end) and at>0:
            try:
                end=f.ptr(at)
                if at<end<=len(p) and end-at<4000:
                    rs=core.rides(f,at)
                    if rs and all(r.id in RN for r in rs): out.append(at)
            except Exception: pass
        j=p.find(hd,j+1)
    return out
if __name__=='__main__':
    SRC='/home/claude/out175/000'; BAK='/home/claude/p1rec/savebak_lordmounts'; os.makedirs(BAK,exist_ok=True)
    for fn in sorted(os.listdir(SRC)):
        fp=os.path.join(SRC,fn)
        if not os.path.isfile(fp) or fn.endswith('.bak') or fn in('Global','Auto - Copy') or not ('Ism_3' in fn or fn in('Auto','Route_Ism')): continue
        raw=open(fp,'rb').read(); p=bytearray(core.unpack(raw)); f=core.SaveFile(p)
        want=[]
        for u in f.units():
            if u.person in LORDS:
                r=blob_ride(p,u)
                if r: want.append((LORDS[u.person],r))
        ps=core.party_store(f)
        if not ps or not want: print(fn,'-'); continue
        ls=lists(f); main=ps[1]; assert main in ls,(fn,hex(main),[hex(x) for x in ls])
        n=0; note=[]
        for at in sorted(ls,reverse=True):
            f=core.SaveFile(p); rs=core.rides(f,at); add=[r for nm,r in want if not any(x.id==r.id and x.serial==r.serial for x in rs)]
            if add: p=bytearray(core.with_rides(f,at,rs+add)); n+=1; note.append((hex(at),len(rs),[RN[r.id][4:] for r in add]))
        if n:
            if not os.path.exists(os.path.join(BAK,fn)): shutil.copy2(fp,os.path.join(BAK,fn))
            core.SaveTree.read(p); f=core.SaveFile(p); f.units(); core.rides(f,core.party_store(f)[1])
            open(fp,'wb').write(core.pack(raw,p))
        print(fn,[(nm,RN[r.id][4:],r.owner,r.serial) for nm,r in want],'lists',len(ls),'changed',n,note[:3],flush=True)
