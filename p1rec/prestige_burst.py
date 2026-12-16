"""Run after Skill edits. Default audits only. --apply clears five approved Burst links."""
import os, shutil, struct, sys
from pathcmd3_common import SK, G
from prestige_data import E, LV
from tier_groups import groups, famkey
from isfile import IsFile

names = ('闇討ち', '鎧葬流', '活発', '機械の体', '殺意')
links = {'SID_FW_P_' + n: 'SID_' + n + '＋' for n in names}
path = G + 'Skill.bin'
backup = os.path.join(os.path.dirname(__file__), 'bak_prestige_burst', 'Skill.bin')
person = SK(G + 'Person.bin')
growth = IsFile(open(G + 'Growth.bin', 'rb').read())
headers = {n if isinstance(n, str) else growth.pstr(n): a for a,n in growth.labels}

def audit(s):
    group = {k:g for g in groups(s) for k in g}
    assert {k for k in s.rows if k and k.startswith('SID_FW_P_')} == {e[0] for e in E}
    learned = set()
    for sid, base, owner, en, *_ in E:
        if owner.startswith('PID_'):
            owner, = [v for v in person.get(owner,12) if v != 'LID_汎用']
        a = headers[owner]
        b = growth.target(a+32)[1]
        rows = [b+72*i for i in range(struct.unpack_from('<H',growth.data,a+18)[0])]
        tiers = [(growth.data[r+32],growth.target(r+40)[1]) for r in rows if r+40 in growth.ptr]
        assert [lv for lv,k in tiers if k == sid] == [LV], (owner,sid,tiers)
        g = group[sid]
        assert base in g and g[-1] == sid, (en,g)
        for k in g[:-1]:
            assert s.get(k,12) < s.get(sid,12) and famkey(s,k) == famkey(s,sid), (en,k)
            assert [base] not in (s.get(k,31) or []) or [sid] in s.get(k,31), (en,k)
            learned.add(k)
        for lv,k in tiers:
            if lv < LV and k in s.rows and not k.startswith("SID_[e]") and famkey(s,k) == famkey(s,sid):
                assert k in g[:-1], (en,k,lv)
        target = s.get(sid,122)
        assert not target or (sid,target) == ('SID_FW_P_流気功','SID_七星遁甲'), (en,target)
    print(len(E), 'Prestige families,',len(learned),'preceding tiers checked')

s = SK(path)
if sys.argv[1:] == ['--apply']:
    os.makedirs(os.path.dirname(backup), exist_ok=True)
    if not os.path.exists(backup):
        shutil.copyfile(path,backup)
    before = SK(backup)
    for k,v in links.items():
        assert before.get(k,122) == v and s.get(k,122) in (None,v)
        a = s.o(k)+s.F[122][3]
        s.K.ptr.pop(a,None)
        struct.pack_into('<Q',s.K.data,a,0)
    audit(s)
    tmp = path+'.burst.tmp'
    s.save(tmp)
    after = SK(tmp)
    audit(after)
    assert list(before.rows) == list(after.rows)
    diff = {(k,j) for k in after.rows if k for j in range(len(after.F))
            if before.get(k,j) != after.get(k,j)}
    assert diff == {(k,122) for k in links}, diff
    os.replace(tmp,path)
else:
    audit(s)
