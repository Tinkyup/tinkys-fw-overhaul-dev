import sys,os,struct,json
for p in ('/home/claude/p1rec','/home/claude/gd','/home/claude','/home/claude/work72'): sys.path.insert(0,p)
from sk import SK
from isfile import IsFile; from isschema import Schema; from dump import cell, key
_K=IsFile(open('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Growth.bin','rb').read()); _sc=Schema(_K)
_inst=[i for i in _sc.inst if i['name']=='技能習得'][0]; _F=_sc.types[_inst['type']]['fields']
def rows_of(lid):
    for r in range(_inst['count']):
        a=_inst['rows']+48*r
        if key(_K,a)==lid:
            c=struct.unpack_from('<H',_K.data,a+0x12)[0]
            if not c: return []
            tg=_K.target(a+0x20)[1]; return [[cell(_K,tg+72*i,f) for f in _F] for i in range(c)]
    return None
import msbtx
R='/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G=R+'GameData/'
S=SK(G+'Skill.bin'); I=SK(G+'Item.bin'); P=SK(G+'Person.bin')
def M(fn):
    p=R+f'Msg/USen/{fn}.msbt.zst'; m,_=msbtx.load(p if os.path.exists(p) else f'/home/claude/msg_in/usen/USen/{fn}.msbt.zst'); return m
MS=M('Skill'); MI=M('Item')
def txt(m,l):
    if not l or l not in m.labels: return None
    return m.texts[m.labels[l]].split(b'\0')[0].decode('utf8','replace')
def dec(label, args):
    if not label or label not in MS.labels: return None
    b=MS.texts[MS.labels[label]]; out=bytearray(); i=0; res=''
    while i<len(b):
        c=b[i]
        if c==0x0e:
            if b[i+1]==1 and b[i+2]==0:
                idx=b[i+3]; res+=out.decode('utf8','replace'); out=bytearray()
                if args and idx<len(args): res+=args[idx]
            if b[i+1]==4:
                j=i+7; l1=b[j]; t1=b[j+2:j+2+l1]; j=j+2+l1; l2=b[j]; t2=b[j+2:j+2+l2]
                out+=t2; i=j+2+l2; continue
            i+=7; continue
        if c==0: break
        out.append(c); i+=1
    res+=out.decode('utf8','replace')
    return ' '.join(res.split())
FIX={'SID_魔法指揮':'Lend Magic','SID_魔盾の構え':'Resist Stance'}
def name(sid):
    it=S.get(sid,124)
    if S.get(sid,38)==20 and it: n=dec(I.get(it,0),[]) if False else None
    if S.get(sid,38)==20 and it:
        l=I.get(it,0); b=MI.texts[MI.labels[l]]; return b.split(b'\0')[0].decode('utf8','replace').split('\x0e')[0]
    base=sid.rstrip('＋'); plus='+'*(len(sid)-len(base))
    nm=FIX.get(base) or (txt(MS,S.get(base if base in S.rows else sid,0)) or '').split('\x0e')[0] or None
    if nm is None: nm=(txt(MS,S.get(sid,0)) or '?').split('\x0e')[0]
    return nm+plus
def kind(sid):
    if S.get(sid,38)==20: return 'Magic'
    return {1:'Ability',2:'Combat art'}.get(S.get(sid,8),'Other')
def effect(sid):
    if S.get(sid,38)==20:
        it=S.get(sid,124); return dec_item(I.get(it,2)) if it=='IID_FW_誘引' else None
    return dec(S.get(sid,2), S.get(sid,3))
def dec_item(l):
    b=MI.texts[MI.labels[l]]; return ' '.join(b.split(b'\0')[0].decode('utf8','replace').split())
TY={0:'Sword',1:'Spear',2:'Axe',3:'Bow',4:'Fist',5:'Black magic',6:'White magic',8:'Infantry',9:'Cavalry',10:'Armor',11:'Flying',12:'Command'}
COLS=[0,1,2,3,4,5,6,8,9,11,10,12]
