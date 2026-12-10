import sys; sys.path[:0]=['/home/claude/blendwork','/mnt/c/Users/cheng/AppData/Local/Temp']
import survey
KEY=('ハルヴィン','JID_バトルマスター','W3'); survey.D['looks'][KEY]=dict(survey.D['looks'][KEY], anim='AB_990FA_W3')
print('weapon', survey.D['looks'][KEY].get('右手'))
R=survey.one({'key':KEY,'body':'CD_054r','poses':[('IdleLoop',i/120) for i in range(0,120,4)]})
for p,res in sorted(R['poses'].items(), key=lambda x:x[0][1]):
    if isinstance(res,dict): print(round(p[1]*120), {g:(sum(a[1] for a in wx), sum(a[2] for a in wx)) for g,(rb,rm,wx,nv) in res.items() if any(a[2] for a in wx)})
