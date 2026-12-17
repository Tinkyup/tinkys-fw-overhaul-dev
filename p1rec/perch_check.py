"""Offline perch check with update 131072 mounted. Run from project root."""
from perch_native import Bank, M, ROOT, V, WANT, check_index, zstandard
import sys
sys.path[:0]=[str(ROOT/'work72'),str(ROOT/'orpvoice')]
from sk import SK,cell
from swopus import decode

def rows(name,table):
    s=SK(M.parent/'GameData'/(name+'.bin'))
    i=next(i for i in s.S.inst if i['name']==table)
    t=s.S.types[i['type']]
    for n in range(i['count']):
        o=i['rows']+n*t['rs']
        yield [cell(s.K,o,f) for f in t['fields']]

people=SK(M.parent/'GameData/Person.bin')
questions=list(rows('Facility','止まり木質問'))
participants={r[0] for r in questions}
assert participants <= {r[0] for r in rows('FacilityScene','施設_キャラ反応')}
expressions=dict(rows('FacilityScene','施設_PTV表情'))
voices={r[0] for r in rows('AssetTable','容姿情報')}
sequences={}
for path in (V/'Data/Voice').glob('*V_System*.elf.zst'):
    mod=M/path.relative_to(V)
    bank=Bank(zstandard.decompress((mod if mod.exists() else path).read_bytes()))
    for key in bank.seq:
        if key.endswith(b'_Bird'):
            assert key not in sequences
            sequences[key]=[c for c,_ in bank.bird(key)[1]]
for pid in participants:
    code=people.get(pid,1)+'0'
    assert code in voices and f'V_PTV_{code}_Bird'.encode() in sequences,(pid,code)
assert len(sequences)==92+len(WANT)
for k,clips in WANT.items():
    assert sequences[k]==clips
    for c in clips:
        assert int(c[-2:]) in expressions
for lang in ('EN','JP'):
    index=M/f'V_{lang}.bin'
    check_index(index)
    inv=bytes(range(255,-1,-1))
    data=index.read_bytes()[1:-4].split(b'\0')[:-1]
    paths={a.translate(inv).decode():b.translate(inv).decode() for a,b in zip(data[::3],data[1::3])}
    count=0
    for key in WANT:
        for clip in sequences[key]:
            name=clip.decode().replace('V_',f'V_{lang}_',1)
            path=paths[name]
            lip=f'lipsync/V/{lang}/PTV/{clip[6:10].decode()}/{name}.lips'
            audio,mouth=[next((root/p for root in (M,V) if (root/p).is_file())) for p in (path,lip)]
            pcm,h=decode(audio.read_bytes())
            assert pcm.size and pcm.any() and mouth.stat().st_size>0,(name,lang)
            count+=1
    print(lang,count,'decoded with lips')
print(len(questions),'questions rows,',len(participants),'participants,',len(sequences),'voice sequences')
