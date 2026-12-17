"""Add native perch sequences for the missing playable voices, update 131072.
Run from project root. Vanilla input is read-only. No event or combat edits.
"""
from pathlib import Path
import perch_questions as qa
import hashlib, zlib, zstandard
from struct import pack, unpack_from, pack_into, iter_unpack

ROOT = Path(__file__).resolve().parents[1]
V = Path('/mnt/user-data/uploads/131072/romfs/Sound')
M = ROOT/'out143/04007EF01F8AE000/Mods/romfs/Sound'
BACK = ROOT/'p1rec/bak_perch_dialogue'
HAPPY = (11,15,16,17,18,36,37,38,40)
MISSING = 'Cas Mna Lon Fot Tah Ish Gan Gil Lec Shi Cir Che Hyo Day Orp Sol Lyr Lin'.split()
# Reserve unoccupied happy numbers for short acknowledgments from the same actor.
SPARSE = {'Lec': (), 'Gan': (20,), 'Day': (11,), 'Hyo': (36,)}
SUFFIX = ('00','01','Senior_00','Senior_01')
aliases = {}
def pool(code):
    src = code + ('9' if code in ('Cir','Che') else '0')
    nums = HAPPY
    if code in SPARSE:
        nums = SPARSE[code] + (15,16,17,18)
        for n, suffix in zip(nums[-4:], SUFFIX):
            aliases[f'{src}_{n}'] = f'{src}_Thanks_{suffix}'
    return [f'V_PTV_{src}_{n:02}'.encode() for n in nums]

WANT = {f'V_PTV_{c}0_Bird'.encode(): pool(c) for c in MISSING}
def hashpair(key):
    # 0x1016b0 calls 0xfdf60 and 0xfdfe0, forward and reverse CRC32.
    return pack('<II', zlib.crc32(key), zlib.crc32(key[::-1]))

class Bank:
    def __init__(self, raw):
        self.raw = raw
        assert raw[:6] == b'\x7fELF\x02\x01' and unpack_from('<H',raw,60)[0] == 7
        off = unpack_from('<Q',raw,40)[0]
        self.head = [list(unpack_from('<IIQQQQIIQQ',raw,off+i*64)) for i in range(7)]
        self.parts = [bytearray(raw[h[4]:h[4]+h[5]]) for h in self.head]
        _,_,_,self.data,rels,self.strs,self.syms = self.parts
        self.sid = {s[3]:i for i,s in enumerate(iter_unpack('<IBBHQQ',self.syms)) if s[1]==3}
        self.rel = {a:(x,b) for a,x,b in iter_unpack('<QQq',rels)}
        assert len(self.rel)*24 == len(rels)
        assert {x for x,_ in self.rel.values()} == {self.info(3),self.info(5)}
        self.end = 16 + unpack_from('<Q',self.syms,5*24+16)[0]
        assert self.rel[self.end] == (self.info(3),16)
        assert self.end == 16+560*unpack_from('<Q',self.data,self.end+8)[0]
        assert self.rel[0] == (self.info(3),self.end+16)
        self.seq = {}
        for a in range(16,self.end,560):
            key = self.name(a+40)
            q = self.rel[a+544][1]
            n = unpack_from('<Q',self.data,a+552)[0]
            assert q+528*n <= len(self.data)
            self.seq[key] = (a,q,n)
        self.single = {self.name(a+24) for a in range(self.end+16,self.end+16+528*unpack_from('<Q',self.data,8)[0],528)}
    def info(self,section):
        return self.sid[section]<<32 | 257
    def name(self,a):
        x,b = self.rel[a]
        assert x==self.info(5)
        return bytes(self.strs[b:self.strs.index(0,b)])
    def bird(self,key):
        a,q,n=self.seq[key]
        assert self.data[a:a+8]==hashpair(key)
        assert self.data[a+8:a+16]==pack('<Q',2)
        return self.record(a+16), [self.record(q+i*528) for i in range(n)]
    def record(self,a):
        key=self.name(a+24)
        rec=self.data[a:a+528]
        assert rec[:8]==rec[32:40]==hashpair(key)
        assert all(self.name(a+i)==b'' for i in (88,360,376,392))
        rec[:8]=rec[32:40]=bytes(8)
        return key,bytes(rec)
    def extend(self, rows, parent, child):
        # Grow the sequence array before its list header. Move the existing
        # symbols and ABS64 relocations. New child arrays follow the old data.
        at=self.end
        delta=560*len(rows)
        shift=lambda a: a+delta if a>=at else a
        self.data[at:at]=bytes(delta)
        pack_into('<Q',self.data,at+delta+8,(at-16)//560+len(rows))
        for i,(_,_,_,section,value,size) in enumerate(list(iter_unpack('<IBBHQQ',self.syms))):
            if section==3:
                pack_into('<QQ',self.syms,i*24+8,shift(value),size+(delta if i==5 else 0))
        self.rel={shift(a):(x,shift(b) if x==self.info(3) else b) for a,(x,b) in self.rel.items()}
        def record(a,key,template):
            row=bytearray(template)
            row[:8]=row[32:40]=hashpair(key)
            self.data[a:a+528]=row
            pos=len(self.strs)
            self.strs.extend(key+b'\0')
            self.rel[a+24]=(self.info(5),pos)
            for i in (88,360,376,392):
                self.rel[a+i]=(self.info(5),pos+len(key))
        for key,clips in rows.items():
            self.data[at:at+16]=hashpair(key)+pack('<Q',2)
            record(at+16,key,parent)
            self.rel[at+544]=(self.info(3),len(self.data))
            pack_into('<Q',self.data,at+552,len(clips))
            for clip in clips:
                record(len(self.data),clip,child)
            at+=560
        self.parts[4]=b''.join(pack('<QQq',a,x,b) for a,(x,b) in sorted(self.rel.items()))
        out=bytearray(self.raw[:64])
        for j in sorted(range(1,7),key=lambda j:self.head[j][4]):
            h=self.head[j]
            out.extend(bytes(-len(out)%h[8]))
            h[4:6]=len(out),len(self.parts[j])
            out.extend(self.parts[j])
        out.extend(bytes(-len(out)%8))
        pack_into('<Q',out,40,len(out))
        for h in self.head:
            out.extend(pack('<IIQQQQIIQQ',*h))
        return bytes(out)

def sound_assets(outputs):
    invert=bytes(range(255,-1,-1))
    for lang in ('EN','JP'):
        index=Path(f'V_{lang}.bin')
        raw=(V/index).read_bytes()
        assert raw[:1]==b'\x01' and raw[-5:]==bytes(5)
        fields=raw[1:-4].split(b'\0')[:-1]
        assert len(fields)%3==0
        entries={a.translate(invert).decode():(b.translate(invert).decode(),c)
                 for a,b,c in zip(fields[::3],fields[1::3],fields[2::3])}
        assert len(entries)*3==len(fields)
        extra=bytearray()
        for dst,src in sorted((aliases|qa.SNIPS).items()):
            code=dst[:4]
            name=f'V_{lang}_PTV_{dst}'
            av=f'V_{lang}_AV_{src}'
            audio,kind=entries[av] if dst not in qa.SNIPS else (None,bytes([1]))
            assert name not in entries and kind==b'\x01'
            path=f'stream/V_{lang}/V/{lang}/PTV/{code}/{name}.opus'
            lip=f'lipsync/V/{lang}/PTV/{code}/{name}.lips'
            if dst in qa.SNIPS:
                outputs[Path(path)],outputs[Path(lip)]=qa.clips_for_question(V,lang,dst)
            else:
                outputs[Path(path)]=(V/audio).read_bytes()
                outputs[Path(lip)]=(V/f'lipsync/V/{lang}/AV/{code}/Thanks/{av}.lips').read_bytes()
            extra.extend(name.encode().translate(invert)+b'\0'+path.encode().translate(invert)+b'\0'+kind+b'\0')
            entries[name]=(path,kind)
        outputs[index]=raw[:-4]+extra+bytes(4)
        for clips in WANT.values():
            for clip in clips:
                name=clip.decode().replace('V_',f'V_{lang}_',1)
                path=Path(entries[name][0])
                for file in (path,Path(f'lipsync/V/{lang}/PTV/{path.parent.name}/{name}.lips')):
                    assert outputs.get(file) or (M/file).is_file() or (V/file).is_file(),file

def build():
    outputs={}
    sound_assets(outputs)
    banks=sorted((V/'Data/Voice').glob('data_sound_V_System_*.elf.zst'))
    assert len(banks)==9
    def read(path):return Bank(zstandard.decompress(path.read_bytes()))
    native=0
    templates=set()
    for path in banks:
        bank=read(path)
        for name in bank.seq:
            if name.endswith(b'_Bird'):
                (k,parent),clips=bank.bird(name)
                assert name==k and name not in WANT
                assert [int(c[-2:]) for c,_ in clips]==list(HAPPY)
                templates.update((parent,t) for _,t in clips)
                native+=1
    assert native==92 and len(templates)==1
    parent,child=templates.pop()
    done=set()
    for path in banks:
        bank=read(path)
        rows={key:v for key,v in WANT.items() if key[:-4]+b'12' in bank.single or key[:-4]+b'20' in bank.single}
        if not rows:continue
        assert not done.intersection(rows)
        done.update(rows)
        qa.populate(bank,rows)
        result=bank.extend(rows,parent,child)
        new=Bank(result)
        old=read(path)
        qa.populate(old,rows)
        assert new.seq.keys()==old.seq.keys()|rows.keys() and new.single==old.single
        for name,clips in rows.items():
            assert new.bird(name)==((name,parent),[(k,child) for k in clips])
        delta=new.end-old.end
        move=lambda x:x+delta if x>=old.end else x
        assert new.data[:old.end]==old.data[:old.end]
        assert new.data[new.end+16:len(old.data)+delta]==old.data[old.end+16:]
        assert new.strs.startswith(old.strs)
        for a,(x,b) in old.rel.items():
            assert new.rel[move(a)]==(x,move(b) if x==old.info(3) else b)
        outputs[path.relative_to(V)]=zstandard.ZstdCompressor(level=16).compress(result)
        print(path.name,len(rows))
    assert done==WANT.keys(),WANT.keys()-done
    qa.dialogue(M,V,outputs)
    return outputs

if __name__=='__main__':
    outputs=build()
    BACK.mkdir(exist_ok=True)
    manifest=BACK/'before.txt'
    if not manifest.exists():
        lines=[]
        for path in sorted(outputs):
            dest=M/path
            if dest.exists() and dest.read_bytes()!=outputs[path]:
                (BACK/str(path).replace("../","romfs/")).parent.mkdir(parents=True,exist_ok=True)
                (BACK/str(path).replace("../","romfs/")).write_bytes(dest.read_bytes())
            lines.append(f'{path} '+('unchanged' if dest.exists() and dest.read_bytes()==outputs[path] else 'backup' if dest.exists() else 'absent'))
        manifest.write_text('\n'.join(lines)+'\n')
    assert [x.split()[0] for x in manifest.read_text().splitlines()]==list(map(str,sorted(outputs)))
    changes=0
    for path,data in outputs.items():
        dest=M/path
        if dest.exists() and dest.read_bytes()==data:continue
        if dest.exists():assert dest.read_bytes()==(BACK/str(path).replace("../","romfs/")).read_bytes()
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        changes+=1
    print(len(outputs),'assets, changed',changes,'digest',hashlib.sha256(b''.join(outputs.values())).hexdigest())


def check_index(path):
    """Verify the original 131072 entries without needing a game dump in CI."""
    path=Path(path)
    lang=path.stem[2:]
    original={'EN':'76fbe3043c5ce5471ff9fe280621aa93a5ee5789e5b2d921b6809f52ce024050',
              'JP':'bf7dd5d80b42c012bfddf2a8daa83952a4e6d2f85349f98ca0fbe1b0d98fc2f8'}
    raw=path.read_bytes()
    inv=bytes(range(255,-1,-1))
    tail=bytearray()
    for dst in sorted(aliases|qa.SNIPS):
        name=f'V_{lang}_PTV_{dst}'
        audio=f'stream/V_{lang}/V/{lang}/PTV/{dst[:4]}/{name}.opus'
        lips=f'lipsync/V/{lang}/PTV/{dst[:4]}/{name}.lips'
        for asset in (audio,lips):
            if not (path.parent/asset).stat().st_size:
                raise ValueError(asset)
        tail.extend(name.encode().translate(inv)+b'\0'+audio.encode().translate(inv)+b'\0\x01\0')
    tail.extend(bytes(4))
    if not raw.endswith(tail) or hashlib.sha256(raw[:-len(tail)]+bytes(4)).hexdigest()!=original[lang]:
        raise ValueError(f'Invalid voice index {path}')
