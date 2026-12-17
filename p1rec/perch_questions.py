"""Question dialogue uses standalone PTV entries, distinct from _Bird sequences."""
import sys
from pathlib import Path
import zstandard
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'orpvoice')]
import msbtx

from struct import pack,unpack_from,pack_into,iter_unpack

# Only copy audio and mouth tracks. Never reference an event script.
SNIPS={'Gan0_07':'12_013_m01_014','Gan0_08':'12_105_m01_001','Gan0_09':'14_068_m01_017',
       'Day0_07':'13_002_m01_018','Hyo0_07':'12_015_m01_023',
       'Lec0_07':'14_036_m01_015','Lec0_08':'14_036_m01_042'}
# Lechner's opening interjections end before a pause in each recording.
ENDS={('EN','Lec0_07'):.58,('JP','Lec0_07'):.54,('EN','Lec0_08'):.98,('JP','Lec0_08'):.67}
NUMBERS={
 'Gan':[8,7,8,7,9,7,8,9,7,8,9,7,9,20],
 'Lec':[7,8,8,7,8,7,8,7,8,7,7,8,7,15],
 'Day':[7,11,7,11,7,7,11,7,11,7,7,11,7,11],
 'Hyo':[7,36,7,36,36,7,36,7,7,36,7,36,7,36]}
SLOTS=['m01_01','m01_02']+[f'm02_{n:02}' for n in range(1,11)]+['m03_01','m04_01']

def populate(bank,rows):
    # Insert standalone records after the original singles, before sequence children.
    data=bank.data
    n=unpack_from('<Q',data,8)[0]
    start=bank.end+16
    end=start+n*528
    clips=[('V_PTV_'+c).encode() for c in [*SNIPS,'Lec0_15'] if ('V_PTV_'+c[:4]+'_Bird').encode() in rows]
    if not clips:return
    assert not set(clips)&bank.single
    templates={bank.name(a+24)[:10]:bank.record(a)[1] for a in range(start,end,528)
               if bank.name(a+24) in (b'V_PTV_Lec0_12',b'V_PTV_Day0_11',b'V_PTV_Gan0_20',b'V_PTV_Hyo0_36')}
    size=len(clips)*528
    move=lambda a:a+size if a>=end else a
    bank.rel={move(a):(x,move(b) if x==bank.info(3) else b) for a,(x,b) in bank.rel.items()}
    for i,(_,_,_,section,v,s) in enumerate(list(iter_unpack('<IBBHQQ',bank.syms))):
        if section==3:
            pack_into('<QQ',bank.syms,i*24+8,move(v),s+(size if i==4 else 0))
    data[end:end]=bytes(size)
    pack_into('<Q',data,8,n+len(clips))
    import zlib
    for j,key in enumerate(clips):
        a=end+528*j
        row=bytearray(templates[key[:10]])
        row[:8]=row[32:40]=pack('<II',zlib.crc32(key),zlib.crc32(key[::-1]))
        data[a:a+528]=row
        offset=len(bank.strs)
        bank.strs.extend(key+b'\0')
        bank.rel[a+24]=(bank.info(5),offset)
        for b in (88,360,376,392):bank.rel[a+b]=(bank.info(5),offset+len(key))
        bank.single.add(key)

def clips_for_question(V,lang,dst):
    from swopus import decode,encode
    line=SNIPS[dst]
    stem=f'MID/EV{line[:2]}/{line[3:6]}/V_{lang}_MID_EV{line}'
    raw=(V/f'stream/V_{lang}/V/{lang}/{stem}.opus').read_bytes()
    lip=(V/f'lipsync/V/{lang}/{stem}.lips').read_bytes()
    if (lang,dst) in ENDS:
        end=ENDS[lang,dst]
        pcm,h=decode(raw)
        assert h['sr']==48000 and h['ch']==1
        raw=encode(pcm[:round(end*48000)],raw)
        samples=[(t,x) for t,x in iter_unpack('<ff',lip) if t<end-.04]
        assert samples
        lip=b''.join(pack('<ff',t,x) for t,x in samples+[(end-.02,0)])
    return raw,lip

def dialogue(M,V,outputs):
    for lang in ('USen','CNzh'):
        path=M.parent/'Msg'/lang/'Bird.msbt.zst'
        msg=msbtx.load(str(path))[0]
        empty=msg.atr_recs[msg.labels['MID_SV_Bird_Lin_m01_01']][61:69]
        for code in [*NUMBERS,'Sol','Lyr','Che','Cir']:
            for j,suffix in enumerate(SLOTS):
                r=msg.atr_recs[msg.labels[f'MID_SV_Bird_{code}_{suffix}']]
                if code in NUMBERS:r[53]=NUMBERS[code][j]
                if code in ('Che','Cir'):
                    for l in ('EN','JP'):
                        for parent,ext in ((f'stream/V_{l}/V/{l}','opus'),(f'lipsync/V/{l}','lips')):
                            target=Path(f'{parent}/PTV/{code}0/V_{l}_PTV_{code}0_{r[53]:02}.{ext}')
                            assert not (V/target).exists()
                            outputs[target]=(V/str(target).replace(code+'0',code+'9')).read_bytes()
                else:
                    assert r[53]
                    r[61:69]=empty
        outputs[Path("..")/path.relative_to(M.parent)]=zstandard.ZstdCompressor(level=19).compress(msg.encode())
