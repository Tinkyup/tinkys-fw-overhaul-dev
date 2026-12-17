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
singles=set()
for path in (V/'Data/Voice').glob('*V_System*.elf.zst'):
    mod=M/path.relative_to(V)
    bank=Bank(zstandard.decompress((mod if mod.exists() else path).read_bytes()))
    singles.update(bank.single)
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

# Dialogue is driven by Profile, not the song sequence name.
sys.path.insert(0,str(ROOT))
import msbtx
from perch_questions import SLOTS
profiles=SK(M.parent/'GameData/Profile.bin')
roster={k for k in people.rows if k and people.get(k,3)&1}
assert roster-participants=={'PID_イシュマール'} and participants<=roster
assert roster <= {r[0] for r in rows('FacilityScene','施設_キャラ反応')}
codes={profiles.get(people.get(k,21),15):k for k in participants}
assert len(codes)==89 and codes['Lin']=='PID_FW_リンド'
voicekeys=set()
for language in ('USen','CNzh'):
    file='Msg/'+language+'/Bird.msbt.zst'
    m=msbtx.load(str(M.parent/file))[0]
    orig=msbtx.load(str(ROOT/'p1rec/bak_perch_dialogue/romfs'/file))[0]
    assert m.labels==orig.labels and m.texts==orig.texts
    for c,pid in codes.items():
        for suffix in SLOTS:
            label=f'MID_SV_Bird_{c}_{suffix}'
            i=m.labels[label]
            r=m.atr_recs[i]
            def attr(j):
                offset=int.from_bytes(r[j:j+4],'little')-m._ob
                return bytes(m.atr_tail[offset:]).split(b'\0')[0].decode() if offset>=0 else ''
            assert m.texts[i].strip(b'\0') and attr(12)==pid[4:],label
            assert (r[69],m.aocm[i])==(1,255)
            assert not attr(61) and not attr(65),label
            key=f'V_PTV_{people.get(pid,1)}0_{r[53]:02}'
            assert key.encode() in singles,(label,key)
            voicekeys.add(key)
    print(language,len(codes)*len(SLOTS),'base dialogue slots')
for lang in ('EN','JP'):
    data=(M/f'V_{lang}.bin').read_bytes()[1:-4].split(b'\0')[:-1]
    paths={a.translate(inv).decode():b.translate(inv).decode() for a,b in zip(data[::3],data[1::3])}
    for key in sorted(voicekeys):
        name=key.replace('V_',f'V_{lang}_',1)
        for asset in (paths[name],f'lipsync/V/{lang}/PTV/{key[6:10]}/{name}.lips'):
            path=M/asset
            if not path.exists():path=V/asset
            assert path.stat().st_size>0,path
            if path.is_relative_to(M) and path.suffix=='.opus':assert decode(path.read_bytes())[0].any()
    print(lang,len(voicekeys),'distinct numbered dialogue clips with lips')

# Six conditional rows are the vanilla time-skip and Jester variants.
def keyed(s,table):
    i=next(i for i in s.S.inst if i['name']==table)
    t=s.S.types[i['type']]
    for n in range(i['count']):
        a=i['rows']+n*t['rs']
        yield s.K.pstr(s.K.ptr[a+8][1]),[cell(s.K,a,f) for f in t['fields']]
facility=SK(M.parent/'GameData/Facility.bin')
answers={k[5:] for k,_ in keyed(facility,'止まり木回答')}
assert len(answers)==23 and all(len(r)==12 and set(r[2:])<=answers for r in questions)
def variants(s):
    return {k:r for k,r in keyed(s,'止まり木質問') if r[1]}
assert len(variants(facility))==6
assert variants(facility)==variants(SK(ROOT/'gd/x/GameData/Facility.bin'))
