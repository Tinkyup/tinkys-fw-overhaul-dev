"""WSL Blender -b -P blendwork/test_divine.py. Compare native cloth against donor rigs."""
import sys
from pathlib import Path
sys.path.insert(0,'/home/claude/blendwork')
import survey as s
import numpy as np
work=Path('/home/claude/deliver195/native12')
for new,old,family,w,weapon in [('x04','004','420MA','W1','W1_020'),
                              ('x07','007','418FA','W4','W4_017_Bw'),
                              ('x06','006','414MA','W3','W3_020')]:
    key=new,family,w
    p=Path('Character/CD')/old/('CD_'+old+'.bfres.zst')
    src=s.Body('CD_'+old,str(next(d/p for d in (work/(work/'latest.txt').read_text().strip()/'Mods/romfs',Path(s.RR)) if (d/p).exists())))
    dest=s.Body('CD_'+new,str(work/'atelier/Mods/romfs/Character/CD'/new/('CD_'+new+'.bfres.zst')))
    def original(o):return str(o).replace('CD_'+new,'CD_'+old)
    assert original(src.par)==original(dest.par) and not dest.skip
    assert original(s.udm(src))==original(s.udm(dest))
    import pose_export
    pose_export.Body=lambda name: s._B[name]
    for k,b in [(old,src),(new,dest)]:
        # The Blender solver supports axial capsules and unweighted tips.
        # Approximate type 2 by a forward capsule for the survey only.
        for n,u in s.udm(b).items():
            if u.get('cloth_use_mass_param',[0])[0]:u['cloth_use_mass_param']=[0]
            if len(u.get('col',[]))>2 and u['col'][2]==2:u['col'][2]=0
        s._B['CD_'+k]=b
        s.D['looks'][key]={'体モデル':'CD_'+k,'anim':'AB_'+family+'_'+w,'右手':weapon}
        poses=s.one_({'key':key,'poses':[(clip,f) for clip in ('IdleLoop','AttackC','Attack1','Attack2') for f in (.05,.2,.35,.55,.8)]})['poses']
        print(k,len(poses),list(poses.values())[:1],flush=True)
        assert len(poses)>=5 and all(isinstance(p,dict) and p for p in poses.values())
        print('peak body penetration %', {g:max(p[g][0] for p in poses.values()) for g in next(iter(poses.values()))},flush=True)
