import sys; sys.path.insert(0,'/home/claude/work72')
from sk import SK
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
# 1) melee gauntlets: forbidden for units holding the mount/dismount command (mounted classes)
I=SK(G+'Item.bin'); melee=[]; ranged=[]
for k in list(I.rows):
    if I.get(k,4)==4 and I.get(k,28):
        if I.get(k,18)<=1:
            assert not I.get(k,58),k
            I.strs(k,58,['SID_乗り降り']); melee.append(k)
        else: ranged.append(k)
I.save(G+'Item.bin')
print('melee locked',len(melee)); print('ranged allowed',ranged)
# 2) AnimSet: pegasus gauntlet set, every attack = pegasus ranged throw
A=SK(G+'AnimSet.bin')
src='AB_999FE_W6'; new='AB_999FE_W5'
vals={}
for j in range(1,84):
    v=A.get(src,j); slot=A.F[j][0]
    if v is None or v=='null': continue
    if v=='&': v='AB_999FE_W6_'+slot
    elif v.startswith('&'): v='AB_999FE_W6_'+v[1:]
    elif v[0]=='W' and v.endswith('&'): v='AB_999FE_'+v[:-1]+'_'+slot
    vals[j]=v
R='AB_999FE_W2_AttackR'
for slot in ['Attack1','Attack2','Attack3','AttackC','AttackR','Special1','Special2','SpecialC',
             'AttackM1','AttackM2','AttackM3','AttackMC','SpecialMC',
             'AttackS1','AttackS2','AttackS3','AttackSC','SpecialS1','SpecialSC','BmapAttack1','BmapSpecial1','BmapArtsS']:
    j=[n for n,f in enumerate(A.F) if f[0]==slot][0]; vals[j]=R
A.clone(src,new)
A.sptr(new,0,'汎用女天馬格闘')
for j,v in vals.items(): A.sptr(new,j,v)
A.save(G+'AnimSet.bin')
A2=SK(G+'AnimSet.bin')
print({A2.F[j][0]:A2.get(new,j) for j in range(84) if A2.get(new,j) is not None})
I2=SK(G+'Item.bin'); print(I2.get('IID_鉄の籠手',58), I2.get('IID_乾坤圏',58))
