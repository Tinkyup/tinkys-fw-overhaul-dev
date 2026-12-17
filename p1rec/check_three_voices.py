"""Check deployed or source dialogue against cue banks and both file indexes."""
from three_voices import *
sys.path.insert(0,str(ROOT/"work72"))
from sk import SK,cell
from install_live import TARGETS

def check(root):
    snd=root/'Sound'
    a=SK(root/'GameData/AssetTable.bin')
    i=next(i for i in a.S.inst if i['name']=='容姿情報')
    t=a.S.types[i['type']]
    voices={}
    for n in range(i['count']):
        o=i['rows']+n*t['rs']
        if o+8 in a.K.ptr:
            voices[a.K.pstr(a.K.ptr[o+8][1])]=cell(a.K,o,t['fields'][0])
    for name,c in SPEAKERS.items():assert voices['FID_'+name]==c+'0'
    singles=set()
    for bank in (snd/'Data/Voice').glob('*V_System*.elf.zst'):
        data=Bank(zstandard.decompress(bank.read_bytes()))
        singles.update(data.single)
    used=set()
    for lang in (('USen','CNzh') if snd==M else ('USen','EUen','CNzh')):
        cnt=collections.Counter()
        for f in sorted((M.parent/'Msg/USen').glob('*.msbt.zst')):
            path=root/'Msg'/lang/f.name
            if lang=='EUen':assert path.read_bytes()==f.read_bytes()
            m=load(path)
            if not m.atr or m.atr_es!=74:continue
            for label,i in m.labels.items():
                r=m.atr_recs[i]
                name=attr(m,r,12)
                if name not in SPEAKERS or label.startswith('MID_LGA_'):continue
                assert not attr(m,r,61) and not attr(m,r,65) and 1<=r[53]<=40,label
                cue=f'V_PTV_{voices["FID_"+name]}_{r[53]:02}'
                assert cue.encode() in singles,(label,cue)
                cnt[SPEAKERS[name]]+=1
                used.add(cue)
        print(lang,cnt)
        assert cnt=={'Orp':142,'Cir':134,'Che':134}
    for lang in ('EN','JP'):
        inv=bytes(range(255,-1,-1))
        data=(snd/f'V_{lang}.bin').read_bytes()[1:-4].split(b'\0')[:-1]
        paths={a.translate(inv).decode():b.translate(inv).decode() for a,b in zip(data[::3],data[1::3])}
        for c in SPEAKERS.values():
            distinct=set()
            for n in range(1,41):
                cue=f'V_PTV_{c}0_{n:02}'
                assert cue.encode() in singles
                name=cue.replace('V_',f'V_{lang}_',1)
                audio=(snd/paths[name]).read_bytes()
                lip=(snd/f'lipsync/V/{lang}/PTV/{c}0/{name}.lips').read_bytes()
                pcm,h=decode(audio)
                assert pcm.size and abs(pcm.astype(float)).max()>100 and len(lip)>0 and len(lip)%8==0,(lang,name)
                if cue in used:distinct.add(hashlib.sha256(audio).digest())
            print(lang,c,len(distinct),'distinct dialogue recordings')
if __name__=='__main__':
    if '--live' in sys.argv:
        for dest in TARGETS:check(dest/'Mods/romfs')
    else:check(M.parent)
