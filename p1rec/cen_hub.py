import sys,struct
src=open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]
exec(src)
rs,sl=CH; log=[]
# 1. recruit spot every free-time day (was Mondays only)
for o in find_rows('キャラ_A1_1部',rs,'セントリオン_FW'):
    sc=[x for x in get_scripts(o,sl) if x[0]!='曜日指定']; set_scripts(o,sl,sc); log.append(('FW',sc))
# 2. Cai route free-time story rows: story line once, then the talk menu (Gift / Recruit) at the same spot
groups=['キャラKAI_A1_1部3章','キャラKAI_A1_1部4章','キャラKAI_A102_1部5章']+['キャラKAI_A102_1部%d章'%c for c in range(6,13)]
for g in groups:
    lo,c,b=grp(g)
    rows=[b+rs*k for k in range(c) if s(b+rs*k+32)=='PID_セントリオン']
    for o in rows:
        sc=get_scripts(o,sl); names=[n for n,_ in sc]
        free=('自由行動' in names) or any(n=='フラグチェック' and a and a[0].endswith('自由行動') for n,a in sc)
        if not free or '会話' not in names: continue
        talk=dict(sc)['会話'][0]
        a=[x for x in sc]; i=names.index('会話'); a.insert(i,('!既読済',[talk]))
        bsc=[x for x in sc if x[0]!='会話' and x[0]!='無関心']; bsc.insert(i,('既読済',[talk])); bsc.insert(i+1,('月会話',[]))
        assert len(a)<=6 and len(bsc)<=6,(g,a,bsc)
        set_scripts(o,sl,a); n=append_row(g,rs,o); set_scripts(n,sl,bsc)
        log.append((g,talk))
open(P,'wb').write(F.encode())
for x in log: print(x)
