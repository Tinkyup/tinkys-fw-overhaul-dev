"""Underworld Awakened (覚者) for the Part 3 skirmish groups (owner, 2026-12-23: "Add all 3").

The story's Awakened (PID_SC00_10 / 13 / 15_覚者) have a fixed class and no 成長リスト; their weapons come from the map file, so
they would be unarmed in a skirmish. New rows, existing ones untouched:
Growth.bin 成長リスト: GLID_FW_冥界覚者_炎 / _雷, copies of GLID_修道士 with the class Awakened from Lv 35 and the attack magic the story's
Awakened carry (ファイアー then ボルガノン, サンダー then トロン); the healing magic of GLID_修道士 stays (ライブ then リカバー).
Person.bin 個人: PID_EN_FW_冥界覚者1-3 / PID_EN_女FW_冥界覚者1-3, copies of 冥界炎呪い師 / 冥界雷呪い師 1-3 with those lists. Skills unchanged.

Works on the 131072 tables and on the native 1.2 stage. Run before part3_mix_data.py.
argv: [romfs folder] [--backup folder]. Idempotent; the result is compared with the backup."""
import sys,struct,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'gd'),str(root/'p1rec')]
from part3_mix_data import Table,key
LISTS={'GLID_FW_冥界覚者_炎':{'1':'ファイアー','30':'ボルガノン'},'GLID_FW_冥界覚者_雷':{'1':'サンダー','30':'トロン'}}
CLASSES={'1':'呪い師','20':'プリースト','35':'覚者'}
PEOPLE={f'PID_EN_{sex}FW_冥界覚者{n}':(f'PID_EN_{sex}冥界{mage}呪い師{n}','GLID_FW_冥界覚者_'+mage) for sex,mage in (('','炎'),('女','雷')) for n in (1,2,3)}
SRC='GLID_修道士'
def groups(T):
    i=T.i['成長リスト'];return {key(T.K,i['rows']+48*r):i['rows']+48*r for r in range(i['count'])}
def lines(T,g):
    """{category: {level: entry}} of a growth list"""
    o=groups(T)[g];n=struct.unpack_from('<H',T.K.data,o+18)[0];b=T.K.ptr[o+32][1];F=T.fields('成長リスト');out={}
    rs=T.S.types[T.i['成長リスト']['type']]['rs']
    for c in range(n):
        r=b+rs*c;out[T.K.data[r+32]]={f:T.K.target(r+q[-1])[1] for f,q in F.items() if f!='カテゴリ' and r+q[-1] in T.K.ptr}
    return out
def add_lists(T):
    K=T.K;F=T.fields('成長リスト');rs=T.S.types[T.i['成長リスト']['type']]['rs']
    for new,magic in LISTS.items():
        G=groups(T);assert new not in G;i=T.i['成長リスト'];src=G[SRC];last=max(G.values());end=last+48
        assert end==i['rows']+48*i['count'] and any(o==src for o,_ in K.labels)
        lb=K.ptr[last+32][1];ln=struct.unpack_from('<H',K.data,last+18)[0];line=struct.unpack_from('<H',K.data,lb+rs*(ln-1)+0x16)[0]
        K.insert(end,48);G=groups(T:=reload(T));src=G[SRC];i=T.i['成長リスト']
        n=struct.unpack_from('<H',K.data,src+18)[0];b=K.ptr[src+32][1]
        K.data[end:end+48]=K.data[src:src+48]
        struct.pack_into('<H',K.data,end+0x10,i['count']);struct.pack_into('<H',K.data,end+0x16,line+1)
        K.set_ptr(end+8,('s',new));K.labels.append([end,new]);K.labels.sort(key=lambda l:l[0])
        at=K.append(bytes(K.data[b:b+rs*n]));K.set_ptr(end+32,('d',at))
        for a,v in list(K.ptr.items()):
            if b<=a<b+rs*n:K.ptr[at+a-b]=v
        for c in range(n):
            r=at+rs*c;K.set_ptr(r+8,('s',new));struct.pack_into('<H',K.data,r+0x16,line+2+c)
            want={0:CLASSES,4:magic}.get(K.data[r+32])
            if want:
                for f,q in F.items():
                    if f!='カテゴリ':K.set_ptr(r+q[-1],('s',want[f]) if f in want else None)
        struct.pack_into('<H',K.data,i['at']+0x12,i['count']+1);T=reload(T)
    return T
def reload(T):
    N=Table.__new__(Table);N.K=T.K;N.load();return N
def add_people(T):
    for new,(src,glid) in PEOPLE.items():
        T.clone('個人',src,new);o=T.rows('個人')[new];T.K.set_ptr(o+T.fields('個人')['成長リスト'][-1],('s',glid))
    return T
def same(O,N,sheet,skip):
    """every old row of a flat sheet is unchanged"""
    a,b=O.i[sheet],N.i[sheet];rs=O.S.types[a['type']]['rs'];assert rs==N.S.types[b['type']]['rs'] and b['count']==a['count']+skip
    for r in range(a['count']):
        x,y=a['rows']+rs*r,b['rows']+rs*r
        assert O.K.data[x+0x10:x+0x20]==N.K.data[y+0x10:y+0x20] and O.S.row_canon(a,x)==N.S.row_canon(b,y) and O.S.canon_bytes(x+8,x+16)==N.S.canon_bytes(y+8,y+16),(sheet,r)
def kept(A,B,at,gap,counts):
    """every byte and pointer of table A is in table B, moved by the gap opened at offset at; counts: the changed bytes"""
    mv=lambda x:x+gap if x>=at else x
    a,b=bytearray(A.data),bytearray(B.data);b=b[:at]+b[at+gap:];b=b[:len(a)]
    for d,ptr in ((a,A.ptr),(b,{(t-gap if t>=at else t):0 for t in B.ptr if not at<=t<at+gap})):
        for t in ptr:
            if t+8<=len(d):d[t:t+8]=bytes(8)
    assert {i for i in range(len(a)) if a[i]!=b[i]}==counts
    for t in A.ptr:
        x,y=A.target(t),B.target(mv(t));assert x==y if x[0]=='s' else y==('d',mv(x[1])),t
    assert [[mv(o),n] for o,n in A.labels]==[l for l in B.labels if l[1] not in LISTS]
def verify(O,N,OG,NG):
    for s in O.i:same(O,N,s,len(PEOPLE) if s=='個人' else 0)
    kept(OG.K,NG.K,max(groups(OG).values())+48,48*len(LISTS),{OG.i['成長リスト']['at']+0x12})
    a,b=groups(OG),groups(NG);assert list(b)==list(a)+list(LISTS)
    for g in a:assert lines(OG,g)==lines(NG,g) and OG.K.data[a[g]+0x10:a[g]+0x20]==NG.K.data[b[g]+0x10:b[g]+0x20],g
    base=lines(OG,SRC)
    for g,magic in LISTS.items():assert lines(NG,g)=={**base,0:CLASSES,4:magic}
    p=N.rows('個人');F=N.fields('個人')
    for new,(src,glid) in PEOPLE.items():
        c,d=N.S.row_canon(N.i['個人'],p[src]),N.S.row_canon(N.i['個人'],p[new])
        assert {f for f in F if c[f]!=d[f]}=={'成長リスト'} and N.get('個人',p[new],'成長リスト')==glid
    ids=[struct.unpack_from('<H',N.K.data,o+0x16)[0] for o in p.values()];assert len(set(ids))==len(ids) and len(p)==N.i['個人']['count']
def main(argv):
    backup=root/'p1rec/bak_part3awakened'
    if '--backup' in argv:i=argv.index('--backup');backup=Path(argv[i+1]);argv=argv[:i]+argv[i+2:]
    folder=(Path(argv[0]) if argv else root/'out143/04007EF01F8AE000/Mods/romfs')/'GameData'
    names=('Person.bin','Growth.bin');raw=[(folder/n).read_bytes() for n in names]
    done='PID_EN_FW_冥界覚者1' in Table(raw[0]).rows('個人')
    old=[(backup/n).read_bytes() for n in names] if done else raw
    new=[f(Table(x)).K.encode() for f,x in zip((add_people,add_lists),old)]
    (O,OG),(N,NG)=[[Table(x) for x in s] for s in (old,new)];verify(O,N,OG,NG)
    if done:assert new==raw,'not the tables this script writes'
    else:
        backup.mkdir(parents=True,exist_ok=True)
        for n,x,y in zip(names,raw,new):
            assert not (backup/n).exists() or (backup/n).read_bytes()==x,'backup differs'
            shutil.copy2(folder/n,backup/n);(folder/n).write_bytes(y)
    print('Already applied, checked against' if done else 'Applied, backup',backup,'|',len(PEOPLE),'persons,',len(LISTS),'growth lists added')
if __name__=='__main__':main(sys.argv[1:])
