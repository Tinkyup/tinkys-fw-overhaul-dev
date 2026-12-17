"""Restore numbered voice playback on mod dialogue, after perch_native.py.
Preserve cutscene content, unvoiced ambient balloons and valid perch assignments.
"""
from pathlib import Path
import collections, re, sys, shutil, hashlib, zstandard
from perch_native import M, V, ROOT, Bank
sys.path[:0]=[str(ROOT),str(ROOT/'orpvoice')]
import msbtx
from swopus import decode

BK=ROOT/'p1rec/bak_three_voices'
SPEAKERS={'チルネシュ':'Cir','チェイエン':'Che','オルフェウス':'Orp'}
# PTV numbers are the Msg.msbp PartVoice enum. One pair per hub month.
HUB={
 'Cir':[(36,16),(32,11),(11,36),(16,19),(11,16),(15,17),(18,22),(33,17),(32,16),(36,11),
        (11,20),(17,22),(18,37),(32,22),(17,31),(16,18),(11,36),(26,16),(11,19),(22,17)],
 'Che':[(30,17),(18,22),(32,17),(33,26),(26,22),(17,18),(32,17),(22,18),(17,37),(26,36),
        (11,20),(18,22),(32,37),(22,17),(17,22),(18,11),(11,15),(16,17),(17,22),(22,11)],
 'Orp':[(18,17),(17,11),(17,18),(11,17),(17,11),(17,37),(17,11),(18,17),(37,18),(17,11),
        (18,11),(17,37),(18,17),(17,18),(37,18),(18,11),(17,11),(18,11),(17,37),(18,37)]}
MONTHS=[f'LG_{part}_M{n:02}' for part,months in [(1,range(2,13)),(2,range(1,5)),(3,range(2,7))] for n in months]
def attr(m,r,j):
    off=int.from_bytes(r[j:j+4],'little')-m._ob
    return m.atr_tail[off:m.atr_tail.index(0,off)].decode() if 0<=off<len(m.atr_tail) else ''

def choose(f,l,c):
    if f in MONTHS:return HUB[c][MONTHS.index(f)][int(l[-3:])-1]
    match=re.search(r'_m(\d\d)',l)
    n=int(match[1]) if match else 0
    last=int(l.split('_')[-1].lstrip('m'))
    if f=='Die':return 14 if 'RETREAT' in l else 23
    if f=='Gmap_Wait':return 18 if 'Condition03' in l else 36 if 'Condition07' in l else 17
    if f=='Gmap_CaptureAnimal':return 26
    if f=='Gmap_Explore':return 17
    if f=='GiftReaction':return 40
    if f=='LikesDislikes':return (26,17,11,16)[n-1]
    if f=='Levelup':
        if '_Min_' in l:return 26
        if '_Max_' in l:return 11
        return (22,15,11)[last]
    if f=='Classchange':return (15,22,11)[last]
    if f=='Arena_Train':return (36,22,37,19,20,11)[n-1]
    if f=='Meal':return ((11,20),(17,37),(26,14))[n-1][last-1]
    if f=='Thermae':return (17,16,11)[last-1] if n==1 else 20 if n==2 else 11
    if f=='Stage_Act':return (16,11,17,26)[n-1]
    if f=='Stage_Watch':return (11,17,14)[n-1]
    if f=='Serve':return (17,22,37,11,26,18)[last-1] if n==1 else (11,37,16,26)[n-2]
    if f=='Scout':return (32,36,17,30,18,11,14,17)[n-1] if last==1 else (17,36)[last-2]
    raise ValueError((f,l))

def load(path):return msbtx.load(str(path))[0]
def plan(m,f):
    result={}
    for l,i in m.labels.items():
        r=m.atr_recs[i]
        c=SPEAKERS.get(attr(m,r,12))
        if not c or l.startswith('MID_LGA_'):continue
        refs={attr(m,r,j) for j in (61,65)}-{''}
        if r[53] and not refs:continue
        assert not refs or refs=={f'MID_EV_DIE_SC00_08_{c}_001'}
        v=choose(f,l,c)
        if c=='Orp' and f not in MONTHS:
            # Orpheus has six phrases, not a full set of conversational sounds.
            if f=='Scout' and l.endswith('m01_002'):v=17
            elif v in (14,23,26,30,40):v=18
            elif v in (11,16,19,20):v=11
            elif v in (22,37):v=37
            else:v=17
        result[l]=(c,v)
    return result

def verify(base,current,changes):
    assert current.labels==base.labels and current.texts==base.texts
    assert current.aocm==base.aocm and current.atr_tail==base.atr_tail
    for l,i in base.labels.items():
        a=bytearray(base.atr_recs[i]);b=current.atr_recs[i]
        if l in changes:
            a[53]=changes[l][1]
            for j in (61,65):
                assert not attr(current,b,j)
                a[j:j+4]=b[j:j+4]
        assert a==b,l

def apply():
    BK.mkdir(exist_ok=True)
    out=M.parent/'Msg'
    plans={}
    changes=0
    for lang in ('USen','CNzh'):
        total=collections.Counter()
        for path in sorted((out/lang).glob('*.msbt.zst')):
            f=path.name.split('.')[0]
            m=load(path)
            if not m.atr or m.atr_es!=74:continue
            bp=BK/lang/path.name
            base=load(bp) if bp.exists() else m
            edits=plan(base,f)
            if not edits:continue
            if lang=='USen':plans[f]=edits
            else:assert plans[f]==edits
            if not bp.exists():
                bp.parent.mkdir(exist_ok=True)
                shutil.copyfile(path,bp)
                base=load(bp)
            dirty=False
            for l,(c,v) in edits.items():
                r=m.atr_recs[m.labels[l]]
                total[c]+=1
                if r[53]!=v:r[53]=v;dirty=True
                for j in (61,65):
                    if attr(m,r,j):
                        empty=next(a[j:j+4] for a in m.atr_recs if not attr(m,a,j) and int.from_bytes(a[j:j+4],'little')>=m._ob)
                        r[j:j+4]=empty
                        dirty=True
            verify(base,m,edits)
            if dirty:
                path.write_bytes(zstandard.ZstdCompressor(level=19).compress(m.encode()))
                changes+=1
            verify(base,load(path),edits)
        print(lang,total)
        assert sum(total.values())==322
    return changes

def fill_audio():
    added=[]
    for code in ('Cir','Che'):
        for lang in ('EN','JP'):
            for n in range(1,41):
                for parent,ext in ((f'stream/V_{lang}/V/{lang}','opus'),(f'lipsync/V/{lang}','lips')):
                    rel=Path(f'{parent}/PTV/{code}0/V_{lang}_PTV_{code}0_{n:02}.{ext}')
                    src=V/str(rel).replace(code+'0',code+'9')
                    assert not (V/rel).exists()
                    if (M/rel).exists():
                        assert (M/rel).read_bytes()==src.read_bytes()
                    else:added.append((rel,src))
    manifest=BK/'absent.txt'
    if not manifest.exists():manifest.write_text(''.join(str(k)+'\n' for k,_ in added))
    for k,src in added:
        assert str(k) in manifest.read_text().splitlines()
        shutil.copyfile(src,M/k)
    return len(added)

if __name__=='__main__':
    print('updated',apply(),'banks and',fill_audio(),'audio/lip assets')
